import os
import socket
import time

import psycopg2
import requests

DB = {
    "host": os.getenv("DB_HOST", "db"),
    "dbname": os.environ["POSTGRES_DB"],
    "user": os.environ["POSTGRES_USER"],
    "password": os.environ["POSTGRES_PASSWORD"],
}
INTERVAL = int(os.getenv("CHECK_INTERVAL", "30"))
TIMEOUT = 5


def connect():
    """Keep trying until the database accepts connections."""
    while True:
        try:
            conn = psycopg2.connect(**DB)
            conn.autocommit = True
            return conn
        except psycopg2.OperationalError as exc:
            print(f"Database not ready: {exc}", flush=True)
            time.sleep(3)


def elapsed_ms(start):
    return round((time.perf_counter() - start) * 1000, 2)


def run_check(check_type, address, port):
    """Return (success, latency_ms, status_code, error). Checked by the pipeline."""
    start = time.perf_counter()
    try:
        if check_type == "http":
            resp = requests.get(address, timeout=TIMEOUT)
            ok = resp.status_code < 400
            return ok, elapsed_ms(start), resp.status_code, None if ok else f"HTTP {resp.status_code}"
        if check_type == "tcp":
            with socket.create_connection((address, port), timeout=TIMEOUT):
                pass
            return True, elapsed_ms(start), None, None
        if check_type == "dns":
            socket.gethostbyname(address)
            return True, elapsed_ms(start), None, None
        return False, None, None, f"check type '{check_type}' not implemented yet"
    except Exception as exc:
        return False, None, None, str(exc)[:200]


def main():
    conn = connect()
    while True:
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT id, name, check_type, address, port FROM targets WHERE enabled"
                )
                for tid, name, ctype, addr, port in cur.fetchall():
                    ok, ms, code, err = run_check(ctype, addr, port)
                    cur.execute(
                        "INSERT INTO check_results (target_id, success, latency_ms, status_code, error) "
                        "VALUES (%s, %s, %s, %s, %s)",
                        (tid, ok, ms, code, err),
                    )
                    print(f"{name}: {'UP' if ok else 'DOWN'} {ms} ms {err or ''}", flush=True)
        except psycopg2.Error as exc:
            print(f"Database error, reconnecting: {exc}", flush=True)
            conn = connect()
        time.sleep(INTERVAL)


if __name__ == "__main__":
    main()
