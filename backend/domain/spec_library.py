from fastapi import HTTPException


def specification(conn,code):
    row = conn.execute("SELECT * FROM shell_specs WHERE code=%s",(code,)).fetchone()
    if row is None:
        raise HTTPException(404,"壳件焊核规格不存在")
    return row


def baseline(conn,code):
    return conn.execute(
        "SELECT * FROM reference_sections WHERE spec_code=%s ORDER BY code",(code,),
    ).fetchall()
