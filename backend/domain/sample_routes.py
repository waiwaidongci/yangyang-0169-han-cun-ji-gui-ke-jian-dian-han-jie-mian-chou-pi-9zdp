from fastapi import APIRouter, Depends

from domain.coupon_book import CouponInput, SectionInput, coupon_list, cut, read_section
from domain.lot_register import lot
from domain.sampling_plan import authorize, request
from domain.weld_terms import Code
from foundation.auth import require
from foundation.db import transaction

router = APIRouter(prefix="/shell-lots",tags=["下尾抽样计划与截面券"])


@router.post("/{code}/sampling-estimate",status_code=202)
def estimates(code: Code,actor=Depends(require("operator","reviewer"))):
    with transaction() as conn:
        return request(conn,code)


@router.post("/{code}/sampling-plan")
def lock_plan(code: Code,actor=Depends(require("reviewer"))):
    with transaction() as conn:
        return authorize(conn,code)


@router.get("/{code}/coupons")
def coupons(code: Code,actor=Depends(require("operator","reviewer"))):
    with transaction() as conn:
        lot(conn,code)
        return coupon_list(conn,code)


@router.post("/{code}/coupons",status_code=201)
def create_coupon(code: Code,data: CouponInput,actor=Depends(require("operator"))):
    with transaction() as conn:
        return cut(conn,code,data)


@router.post("/{code}/coupons/{coupon}/section",status_code=201)
def witness_section(code: Code,coupon: Code,data: SectionInput,actor=Depends(require("reviewer"))):
    with transaction() as conn:
        return read_section(conn,code,coupon,data,actor)
