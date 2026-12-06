from fastapi import HTTPException
from pydantic import BaseModel, ConfigDict

from domain.coupon_book import coupon_list
from domain.lot_register import collecting, lot
from domain.spec_library import specification
from domain.weld_terms import Proof


class HoldInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    hold_ref: Proof


def quarantine(conn,code,zone,data):
    row = lot(conn,code,lock=True)
    collecting(row)
    limit = specification(conn,row["spec_code"])["min_section_mm"]
    if not any(r["zone_code"] == zone and r["diameter_mm"] is not None and r["diameter_mm"] < limit
               for r in coupon_list(conn,code)):
        raise HTTPException(409,"当前焊区没有低于截面下限的实测券")
    return conn.execute("INSERT INTO zone_quarantines(lot_code,zone_code,hold_ref) VALUES (%s,%s,%s) RETURNING *",
                        (code,zone,data.hold_ref)).fetchone()
