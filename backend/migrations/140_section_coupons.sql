CREATE TABLE destructive_coupons (
    code text PRIMARY KEY,
    lot_code text NOT NULL,
    zone_code text NOT NULL,
    shell_piece integer NOT NULL CHECK (shell_piece > 0),
    cut_ref text UNIQUE NOT NULL,
    UNIQUE (lot_code,zone_code,shell_piece),
    FOREIGN KEY (lot_code,zone_code) REFERENCES sampling_quotas(lot_code,zone_code)
);
CREATE TABLE coupon_readings (
    coupon_code text PRIMARY KEY REFERENCES destructive_coupons(code),
    diameter_mm double precision NOT NULL CHECK (diameter_mm > 0),
    section_ref text UNIQUE NOT NULL,
    read_by bigint NOT NULL REFERENCES app_users(id)
);
CREATE TABLE zone_quarantines (
    lot_code text NOT NULL,
    zone_code text NOT NULL,
    hold_ref text UNIQUE NOT NULL,
    hold_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (lot_code,zone_code),
    FOREIGN KEY (lot_code,zone_code) REFERENCES sampling_quotas(lot_code,zone_code)
);
