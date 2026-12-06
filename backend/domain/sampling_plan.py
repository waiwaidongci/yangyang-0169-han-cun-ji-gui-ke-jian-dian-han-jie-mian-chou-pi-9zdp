from fastapi import HTTPException

from domain.lot_register import lot, zones
from domain.spec_library import baseline, specification
from domain.tail_quantile import fit
from foundation.jobs import enqueue


def request(conn,code):
    current = lot(conn,code,lock=True)
    if current["state"] != "recorded":
        raise HTTPException(409,"已经发出抽批计划")
    current_job = current["model_job_id"]
    if current_job and conn.execute("SELECT status FROM worker_jobs WHERE id=%s",(current_job,)).fetchone()["status"] == "queued":
        return {"job_id":str(current_job)}
    job = enqueue(conn,"weld_quantile_plan",{"code":code})
    conn.execute("UPDATE shell_lots SET model_job_id=%s WHERE code=%s",(job,code))
    return {"job_id":job}


def estimate(conn,payload):
    row = lot(conn,payload["code"],lock=True)
    spec = specification(conn,row["spec_code"])
    score = fit(baseline(conn,spec["code"]),zones(conn,row["code"]),spec["min_section_mm"])
    return {"lot_code":row["code"],"required_section_mm":spec["min_section_mm"],**score}


def plan(conn,code):
    return conn.execute("SELECT * FROM sampling_quotas WHERE lot_code=%s ORDER BY zone_code",(code,)).fetchall()


def authorize(conn,code):
    row = lot(conn,code,lock=True)
    if row["state"] == "sampling":
        return plan(conn,code)
    if row["state"] != "recorded":
        raise HTTPException(409,"已交接壳件批次不再改变计划")
    job = conn.execute("SELECT * FROM worker_jobs WHERE id=%s",(row["model_job_id"],)).fetchone()
    if not job or job["status"] != "completed":
        raise HTTPException(409,"尚无已完成的截面下限估计")
    with conn.cursor() as cur:
        cur.executemany(
            """
            INSERT INTO sampling_quotas(lot_code,zone_code,job_id,sample_min,estimated_p20_mm)
            VALUES (%(code)s,%(zone_code)s,%(job)s,%(sample_min)s,%(estimated_p20_mm)s)
            """,[{"code":code,"job":job["id"],**item} for item in job["result"]["quota_by_zone"]],
        )
    conn.execute("UPDATE shell_lots SET state='sampling' WHERE code=%s",(code,))
    return plan(conn,code)
