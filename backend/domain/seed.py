import math


def seed(conn):
    conn.execute("INSERT INTO shell_specs VALUES ('CAB-DF','蓝屿演示机箱规格 DF',4.7) ON CONFLICT DO NOTHING")
    conn.execute(
        """INSERT INTO shell_lots(code,spec_code,traveler_ref) VALUES ('CAB-LOT','CAB-DF','DF 壳件随工卡 74')
        ON CONFLICT DO NOTHING"""
    )
    with conn.cursor() as cur:
        cur.executemany(
            "INSERT INTO welding_zones VALUES ('CAB-LOT',%s,%s,%s,%s,%s) ON CONFLICT DO NOTHING",
            [("EDGE-A",6,1.0,12,11),("EDGE-B",5,2.5,22,26)],
        )
        rows=[]
        for i in range(50):
            thick=.8+(2*i%21)*.1
            flank=10+(5*i%17)
            overlap=10+(7*i%23)
            size=2.3+.85*thick+.023*flank+.025*overlap+.16*math.sin(i)
            rows.append((f"SECTION-{i:02}",thick,flank,overlap,size))
        cur.executemany("INSERT INTO reference_sections VALUES (%s,'CAB-DF',%s,%s,%s,%s) ON CONFLICT DO NOTHING",rows)
