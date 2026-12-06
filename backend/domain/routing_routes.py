from fastapi import APIRouter, Depends

from domain.quarantine import HoldInput, quarantine
from domain.routing_card import CardInput, issued_card, sign
from domain.weld_terms import Code
from foundation.auth import require
from foundation.db import transaction

router = APIRouter(prefix="/shell-lots",tags=["焊区隔离与样件余量卡"])


@router.post("/{code}/zones/{zone}/quarantine",status_code=201)
def preserve(code: Code,zone: Code,data: HoldInput,actor=Depends(require("reviewer"))):
    with transaction() as conn:
        return quarantine(conn,code,zone,data)


@router.post("/{code}/routing-card")
def post(code: Code,data: CardInput,actor=Depends(require("reviewer"))):
    with transaction() as conn:
        return sign(conn,code,data,actor)


@router.get("/{code}/routing-card")
def read(code: Code,actor=Depends(require())):
    with transaction() as conn:
        return issued_card(conn,code)
