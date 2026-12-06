from typing import Annotated

from fastapi import HTTPException
from pydantic import BaseModel, ConfigDict, Field

from domain.spec_library import specification
from domain.weld_terms import Code, Proof, ZoneDimensions


class ZoneInput(ZoneDimensions):
    zone_code: Code
    pieces: Annotated[int, Field(ge=2,le=500)]


class LotInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    code: Code
    spec_code: Code
    traveler_ref: Proof
    zones: list[ZoneInput] = Field(min_length=1,max_length=24)


def lot(conn,code,*,lock=False):
    row = conn.execute(
        "SELECT * FROM shell_lots WHERE code=%s" + (" FOR UPDATE" if lock else ""),(code,),
    ).fetchone()
    if row is None:
        raise HTTPException(404,"壳件抽批档案不存在")
    return row


def zones(conn,code):
    return conn.execute(
        "SELECT * FROM welding_zones WHERE lot_code=%s ORDER BY zone_code",(code,),
    ).fetchall()


def enter(conn,data):
    specification(conn,data.spec_code)
    row = conn.execute(
        "INSERT INTO shell_lots(code,spec_code,traveler_ref) VALUES (%s,%s,%s) RETURNING *",
        (data.code,data.spec_code,data.traveler_ref),
    ).fetchone()
    with conn.cursor() as cur:
        cur.executemany(
            """
            INSERT INTO welding_zones(lot_code,zone_code,pieces,stack_mm,flank_mm,overlap_mm)
            VALUES (%(lot)s,%(zone_code)s,%(pieces)s,%(stack_mm)s,%(flank_mm)s,%(overlap_mm)s)
            """,[{"lot":data.code,**zone.model_dump()} for zone in data.zones],
        )
    return {**row,"zones":zones(conn,data.code)}


def collecting(row):
    if row["state"] != "sampling":
        raise HTTPException(409,"当前壳件批未处于截面抽样阶段")
