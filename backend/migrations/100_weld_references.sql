CREATE TABLE shell_specs (
    code text PRIMARY KEY,
    description text NOT NULL,
    min_section_mm double precision NOT NULL CHECK (min_section_mm > 0)
);
CREATE TABLE reference_sections (
    code text PRIMARY KEY,
    spec_code text NOT NULL REFERENCES shell_specs(code),
    stack_mm double precision NOT NULL CHECK (stack_mm > 0),
    flank_mm double precision NOT NULL CHECK (flank_mm > 0),
    overlap_mm double precision NOT NULL CHECK (overlap_mm > 0),
    diameter_mm double precision NOT NULL CHECK (diameter_mm > 0)
);
