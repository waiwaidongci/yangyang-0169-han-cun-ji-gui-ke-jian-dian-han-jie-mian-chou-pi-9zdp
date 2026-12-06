CREATE TABLE shell_review_cards (
    lot_code text PRIMARY KEY REFERENCES shell_lots(code),
    card_ref text UNIQUE NOT NULL,
    reviewer_id bigint NOT NULL REFERENCES app_users(id),
    signed_at timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE routing_totals (
    lot_code text NOT NULL REFERENCES shell_review_cards(lot_code),
    zone_code text NOT NULL,
    coupons integer NOT NULL CHECK (coupons > 0),
    warehouse_pieces integer NOT NULL CHECK (warehouse_pieces >= 0),
    held_pieces integer NOT NULL CHECK (held_pieces >= 0),
    PRIMARY KEY (lot_code,zone_code),
    FOREIGN KEY (lot_code,zone_code) REFERENCES welding_zones(lot_code,zone_code)
);
