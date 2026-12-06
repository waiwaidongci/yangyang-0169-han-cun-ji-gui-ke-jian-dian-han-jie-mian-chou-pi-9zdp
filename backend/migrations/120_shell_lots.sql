CREATE TABLE shell_lots (
    code text PRIMARY KEY,
    spec_code text NOT NULL REFERENCES shell_specs(code),
    traveler_ref text NOT NULL UNIQUE,
    state text NOT NULL DEFAULT 'recorded' CHECK (state IN ('recorded','sampling','released')),
    model_job_id uuid REFERENCES worker_jobs(id)
);
CREATE TABLE welding_zones (
    lot_code text NOT NULL REFERENCES shell_lots(code),
    zone_code text NOT NULL,
    pieces integer NOT NULL CHECK (pieces BETWEEN 2 AND 500),
    stack_mm double precision NOT NULL CHECK (stack_mm > 0),
    flank_mm double precision NOT NULL CHECK (flank_mm > 0),
    overlap_mm double precision NOT NULL CHECK (overlap_mm > 0),
    PRIMARY KEY (lot_code,zone_code)
);
CREATE TABLE sampling_quotas (
    lot_code text NOT NULL,
    zone_code text NOT NULL,
    job_id uuid NOT NULL REFERENCES worker_jobs(id),
    sample_min integer NOT NULL CHECK (sample_min IN (1,2)),
    estimated_p20_mm double precision NOT NULL CHECK (estimated_p20_mm > 0),
    PRIMARY KEY (lot_code,zone_code),
    FOREIGN KEY (lot_code,zone_code) REFERENCES welding_zones(lot_code,zone_code)
);
