from collections import defaultdict

from fastapi import HTTPException
from pydantic import BaseModel, ConfigDict

from domain.coupon_book import coupon_list
from domain.lot_register import collecting, lot, zones
from domain.sampling_plan import plan
from domain.spec_library import specification
from domain.weld_terms import Proof


class CardInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    card_ref: Proof


def issued_card(conn,code):
    saved = conn.execute("SELECT lot_code,card_ref,signed_at FROM shell_review_cards WHERE lot_code=%s",(code,)).fetchone()
    if saved is None:
        raise HTTPException(404,"尚无该壳件批处理移交通行卡")
    saved["zones"] = conn.execute("SELECT * FROM routing_totals WHERE lot_code=%s ORDER BY zone_code",(code,)).fetchall()
    return saved


def sign(conn,code,data,actor):
    current = lot(conn,code,lock=True)
    if current["state"] == "released":
        old = issued_card(conn,code)
        if old["card_ref"] == data.card_ref:
            return old
        raise HTTPException(409,"抽批移交卡已经固化")
    collecting(current)
    specification_min = specification(conn,current["spec_code"])["min_section_mm"]
    assigned = {row["zone_code"]:row["sample_min"] for row in plan(conn,code)}
    observed = defaultdict(list)
    for coupon in coupon_list(conn,code):
        observed[coupon["zone_code"]].append(coupon["diameter_mm"])
    held = {row["zone_code"] for row in conn.execute("SELECT zone_code FROM zone_quarantines WHERE lot_code=%s",(code,)).fetchall()}
    issues, outcomes = [], []
    for zone in zones(conn,code):
        key = zone["zone_code"]
        sections = observed[key]
        if len(sections) < assigned[key] or any(value is None for value in sections):
            issues.append({"zone_code":key,"reason":"missing_sections","required":assigned[key]})
            continue
        if min(sections) < specification_min and key not in held:
            issues.append({"zone_code":key,"reason":"below_limit_requires_quarantine"})
            continue
        intact = zone["pieces"]-len(sections)
        outcomes.append((code,key,len(sections),0 if key in held else intact,intact if key in held else 0))
    if issues:
        raise HTTPException(409,{"message":"壳件去向证据不足","zones":issues})
    conn.execute("INSERT INTO shell_review_cards(lot_code,card_ref,reviewer_id) VALUES (%s,%s,%s)",(code,data.card_ref,actor["id"]))
    with conn.cursor() as cur:
        cur.executemany("INSERT INTO routing_totals VALUES (%s,%s,%s,%s,%s)",outcomes)
    conn.execute("UPDATE shell_lots SET state='released' WHERE code=%s",(code,))
    return issued_card(conn,code)
