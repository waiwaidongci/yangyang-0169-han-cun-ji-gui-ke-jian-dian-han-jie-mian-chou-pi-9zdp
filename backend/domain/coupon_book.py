from fastapi import HTTPException
from pydantic import BaseModel, ConfigDict

from domain.lot_register import collecting, lot
from domain.weld_terms import Code, Distance, Proof, Units


class CouponInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    code: Code
    zone_code: Code
    shell_piece: Units
    cut_ref: Proof


class SectionInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    diameter_mm: Distance
    section_ref: Proof


def coupon_list(conn,code):
    return conn.execute(
        """
        SELECT c.*,r.diameter_mm,r.section_ref FROM destructive_coupons c
        LEFT JOIN coupon_readings r ON r.coupon_code=c.code
        WHERE c.lot_code=%s ORDER BY c.zone_code,c.shell_piece
        """,(code,),
    ).fetchall()


def cut(conn,code,data):
    collecting(lot(conn,code,lock=True))
    zone = conn.execute(
        "SELECT pieces FROM welding_zones WHERE lot_code=%s AND zone_code=%s",(code,data.zone_code),
    ).fetchone()
    if zone is None:
        raise HTTPException(404,"没有指定的焊区")
    if data.shell_piece > zone["pieces"]:
        raise HTTPException(409,"截面券须对应本焊区的实际壳件序号")
    return conn.execute(
        """
        INSERT INTO destructive_coupons(code,lot_code,zone_code,shell_piece,cut_ref)
        VALUES (%(code)s,%(lot)s,%(zone_code)s,%(shell_piece)s,%(cut_ref)s) RETURNING *
        """,{"lot":code,**data.model_dump()},
    ).fetchone()


def read_section(conn,code,coupon,data,actor):
    collecting(lot(conn,code,lock=True))
    if not conn.execute(
        "SELECT 1 FROM destructive_coupons WHERE code=%s AND lot_code=%s",(coupon,code),
    ).fetchone():
        raise HTTPException(404,"待测截面券不属于当前壳件批")
    return conn.execute(
        "INSERT INTO coupon_readings VALUES (%s,%s,%s,%s) RETURNING *",
        (coupon,data.diameter_mm,data.section_ref,actor["id"]),
    ).fetchone()
