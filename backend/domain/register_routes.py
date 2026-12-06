from fastapi import APIRouter, Depends

from domain.lot_register import LotInput, enter, lot, zones
from domain.spec_library import baseline, specification
from domain.weld_terms import Code
from foundation.auth import require
from foundation.db import transaction

router = APIRouter(tags=["壳件工单与焊区"])


@router.get("/shell-specs/{code}/references")
def refs(code: Code,actor=Depends(require("operator","reviewer"))):
    with transaction() as conn:
        return {"specification":specification(conn,code),"history":baseline(conn,code)}


@router.post("/shell-lots",status_code=201)
def receive(data: LotInput,actor=Depends(require("operator"))):
    with transaction() as conn:
        return enter(conn,data)


@router.get("/shell-lots/{code}")
def detail(code: Code,actor=Depends(require("operator","reviewer"))):
    with transaction() as conn:
        return {**lot(conn,code),"zones":zones(conn,code)}
