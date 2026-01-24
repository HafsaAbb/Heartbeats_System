
CREATE TABLE heartbeat_records (
    id SERIAL PRIMARY KEY,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    bpm INTEGER NOT NULL,
    date DATE NOT NULL,
    time TIME NOT NULL
);

CREATE INDEX idx_date ON heartbeat_records(date);
CREATE INDEX idx_timestamp ON heartbeat_records(timestamp);


SELECT * FROM heartbeat_records;
DELETE FROM heartbeat_records;
SELECT id, bpm, timestamp FROM heartbeat_records ORDER BY id DESC LIMIT 5;
