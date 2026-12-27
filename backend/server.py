#!/usr/bin/env python3
"""NADRA Citizen Management System — Python backend (stdlib only).

University Data Structures project. Fictional demo data only;
not affiliated with NADRA and never connects to real NADRA systems.

Run:  python3 server.py            (http://localhost:8000)
      PORT=9000 python3 server.py

Architecture:
  server.py            REST API (http.server)
  database.py          SQLite persistence
  data_structures/     LinkedList, Queue, PriorityQueue, Stack,
                       Tree, Searching, Sorting (separate .py files)
"""
import json
import os
import re
from datetime import date, datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

import database as db
from data_structures import (
    LinkedList, Queue, PriorityQueue, Stack,
    build_family_tree, preorder, level_order, height,
    linear_search, linear_search_contains, binary_search,
    ALGORITHMS, COMPLEXITY,
)
from data_structures.priority_queue import PRIORITY_LEVELS

# ---------------------------------------------------------------- state
undo_stack = Stack()            # LIFO: add / update / delete operations
token_queue = PriorityQueue()   # emergency > senior/disabled > normal FIFO
normal_queue = Queue()          # plain FIFO view of normal tokens


def load_waiting_tokens():
    """Rebuild in-memory queues from DB (survives server restart)."""
    global token_queue, normal_queue
    token_queue, normal_queue = PriorityQueue(), Queue()
    conn = db.get_connection()
    rows = conn.execute(
        "SELECT * FROM tokens WHERE status='waiting' ORDER BY id").fetchall()
    conn.close()
    for row in rows:
        token = dict(row)
        token_queue.push(token, token["category"])
        if token["category"] == "normal":
            normal_queue.enqueue(token)


# ---------------------------------------------------------------- validation
CNIC_RE = re.compile(r"^\d{5}-\d{7}-\d$")
CONTACT_RE = re.compile(r"^03\d{2}-?\d{7}$")


def validate_citizen(data, exclude_id=None):
    """Return list of error strings (empty = valid)."""
    errors = []
    for field in ["full_name", "cnic", "father_name", "dob", "gender",
                  "address", "family_id", "contact"]:
        if not str(data.get(field) or "").strip():
            errors.append(f"{field} is required")
    if errors:
        return errors
    if not CNIC_RE.match(data["cnic"].strip()):
        errors.append("cnic must be in format 35202-1234567-1")
    if data.get("parent_cnic") and not CNIC_RE.match(data["parent_cnic"].strip()):
        errors.append("parent_cnic must be in format 35202-1234567-1")
    if data["gender"] not in ("Male", "Female", "Other"):
        errors.append("gender must be Male, Female or Other")
    if not CONTACT_RE.match(data["contact"].strip()):
        errors.append("contact must be a Pakistani mobile like 0300-1234567")
    try:
        dob = datetime.strptime(data["dob"], "%Y-%m-%d").date()
        if dob > date.today():
            errors.append("dob cannot be in the future")
        if dob.year < 1900:
            errors.append("dob year must be 1900 or later")
    except ValueError:
        errors.append("dob must be a valid date YYYY-MM-DD")
    existing = db.get_citizen_by_cnic(data["cnic"].strip())
    if existing and existing["id"] != exclude_id:
        errors.append("duplicate CNIC: a citizen with this CNIC already exists")
    return errors


def clean_citizen(data):
    cleaned = {}
    for field in db.CITIZEN_FIELDS:
        value = data.get(field)
        cleaned[field] = value.strip() if isinstance(value, str) and value.strip() else (
            None if field == "parent_cnic" else value)
    return cleaned


# ---------------------------------------------------------------- helpers
def citizens_linked_list():
    """Citizen records managed through our LinkedList structure."""
    linked = LinkedList()
    for citizen in db.all_citizens():
        linked.append(citizen)
    return linked


def age_of(dob_str):
    dob = datetime.strptime(dob_str, "%Y-%m-%d").date()
    today = date.today()
    return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))


def public_undo_entry(entry):
    return {"action": entry["action"],
            "citizen_name": entry["snapshot"].get("full_name"),
            "cnic": entry["snapshot"].get("cnic"),
            "time": entry["time"]}


# ---------------------------------------------------------------- handler
class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):  # keep console readable
        print(f"{self.command} {self.path}")

    # -- plumbing ------------------------------------------------------
    def send_json(self, payload, status=200):
        body = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET,POST,PUT,DELETE,OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def read_json(self):
        length = int(self.headers.get("Content-Length") or 0)
        if not length:
            return {}
        try:
            return json.loads(self.rfile.read(length) or b"{}")
        except json.JSONDecodeError:
            return None

    def do_OPTIONS(self):
        self.send_json({}, 204)

    # -- static frontend ----------------------------------------------
    def send_frontend(self):
        index = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                             "..", "frontend", "index.html")
        try:
            with open(index, "rb") as fh:
                body = fh.read()
        except OSError:
            return self.send_json({"error": "frontend/index.html not found"}, 404)
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def send_asset(self, path):
        name = os.path.basename(path)
        types = {".png": "image/png", ".jpg": "image/jpeg",
                 ".jpeg": "image/jpeg", ".svg": "image/svg+xml"}
        ext = os.path.splitext(name)[1].lower()
        if ext not in types:
            return self.send_json({"error": "asset not found"}, 404)
        file_path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                 "..", "frontend", "assets", name)
        try:
            with open(file_path, "rb") as fh:
                body = fh.read()
        except OSError:
            return self.send_json({"error": "asset not found"}, 404)
        self.send_response(200)
        self.send_header("Content-Type", types[ext])
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    # -- routing -------------------------------------------------------
    def do_GET(self):
        parsed = urlparse(self.path)
        path, query = parsed.path.rstrip("/") or "/", parse_qs(parsed.query)
        q = lambda name, default="": query.get(name, [default])[0]
        try:
            if path.startswith("/assets/"):
                return self.send_asset(path)
            if path in ("/", "/index.html", "/frontend", "/frontend/index.html"):
                return self.send_frontend()
            if path == "/api/health":
                return self.send_json({"status": "ok", "service":
                    "NADRA Citizen Management System (student project, demo data)"})
            if path == "/api/citizens":
                linked = citizens_linked_list()
                return self.send_json({"citizens": linked.to_list(),
                                       "count": len(linked),
                                       "structure": "Singly Linked List"})
            match = re.fullmatch(r"/api/citizens/(\d+)", path)
            if match:
                citizen = db.get_citizen(int(match.group(1)))
                if not citizen:
                    return self.send_json({"error": "citizen not found"}, 404)
                citizen["age"] = age_of(citizen["dob"])
                return self.send_json({"citizen": citizen})
            if path == "/api/search":
                return self.handle_search(q("q"), q("method", "linear"),
                                          q("field", "full_name"))
            if path == "/api/citizens-sort":
                return self.handle_citizen_sort(q("algorithm", "quick"),
                                                q("field", "full_name"))
            if path == "/api/tokens":
                return self.send_json({
                    "waiting": token_queue.to_sorted_list(),
                    "waiting_count": len(token_queue),
                    "next": token_queue.peek(),
                    "rule": "Priority Queue: emergency > senior/disabled > normal (FIFO)"})
            if path == "/api/tokens/history":
                conn = db.get_connection()
                rows = conn.execute(
                    "SELECT * FROM tokens WHERE status='called' "
                    "ORDER BY called_at DESC, id DESC").fetchall()
                conn.close()
                return self.send_json({"history": [dict(r) for r in rows]})
            if path == "/api/undo":
                return self.send_json({
                    "stack_size": len(undo_stack),
                    "next_undo": public_undo_entry(undo_stack.peek())
                                 if not undo_stack.is_empty() else None,
                    "history": [public_undo_entry(e) for e in undo_stack.to_list()],
                    "structure": "Stack (LIFO)"})
            if path == "/api/families":
                citizens = db.all_citizens()
                families = {}
                for c in citizens:
                    families.setdefault(c["family_id"], []).append(c)
                return self.send_json({"families": [
                    {"family_id": fid, "members": len(members),
                     "names": [m["full_name"] for m in members]}
                    for fid, members in sorted(families.items())]})
            match = re.fullmatch(r"/api/family/([\w-]+)/tree", path)
            if match:
                return self.handle_family_tree(match.group(1))
            if path == "/api/reports/stats":
                return self.handle_stats()
            if path == "/api/algorithms":
                return self.send_json({"algorithms": [
                    {"name": name, "type": "sorting", "complexity": COMPLEXITY[name]}
                    for name in ALGORITHMS] + [
                    {"name": "linear", "type": "searching", "complexity": COMPLEXITY["linear"]},
                    {"name": "binary", "type": "searching", "complexity": COMPLEXITY["binary"]}]})
            return self.send_json({"error": "route not found"}, 404)
        except Exception as exc:  # never crash the server on one request
            return self.send_json({"error": str(exc)}, 500)

    def do_POST(self):
        path = urlparse(self.path).path.rstrip("/")
        data = self.read_json()
        if data is None:
            return self.send_json({"error": "invalid JSON body"}, 400)
        try:
            if path == "/api/citizens":
                errors = validate_citizen(data)
                if errors:
                    return self.send_json({"errors": errors}, 422)
                citizen = db.insert_citizen(clean_citizen(data))
                undo_stack.push({"action": "add", "snapshot": citizen,
                                 "time": datetime.now().isoformat(timespec="seconds")})
                return self.send_json({"message": "Citizen registered successfully",
                                       "citizen": citizen}, 201)
            if path == "/api/tokens":
                return self.handle_generate_token(data)
            if path == "/api/tokens/call-next":
                return self.handle_call_next()
            if path == "/api/undo":
                return self.handle_undo()
            if path == "/api/algorithms/run":
                return self.handle_algorithm_run(data)
            return self.send_json({"error": "route not found"}, 404)
        except Exception as exc:
            return self.send_json({"error": str(exc)}, 500)

    def do_PUT(self):
        path = urlparse(self.path).path.rstrip("/")
        match = re.fullmatch(r"/api/citizens/(\d+)", path)
        if not match:
            return self.send_json({"error": "route not found"}, 404)
        citizen_id = int(match.group(1))
        existing = db.get_citizen(citizen_id)
        if not existing:
            return self.send_json({"error": "citizen not found"}, 404)
        data = self.read_json()
        if data is None:
            return self.send_json({"error": "invalid JSON body"}, 400)
        merged = {**existing, **data}
        errors = validate_citizen(merged, exclude_id=citizen_id)
        if errors:
            return self.send_json({"errors": errors}, 422)
        updated = db.update_citizen(citizen_id, clean_citizen(merged))
        undo_stack.push({"action": "update", "snapshot": existing,
                         "time": datetime.now().isoformat(timespec="seconds")})
        return self.send_json({"message": "Citizen updated successfully",
                               "citizen": updated})

    def do_DELETE(self):
        path = urlparse(self.path).path.rstrip("/")
        match = re.fullmatch(r"/api/citizens/(\d+)", path)
        if not match:
            return self.send_json({"error": "route not found"}, 404)
        citizen = db.get_citizen(int(match.group(1)))
        if not citizen:
            return self.send_json({"error": "citizen not found"}, 404)
        db.delete_citizen(citizen["id"])
        undo_stack.push({"action": "delete", "snapshot": citizen,
                         "time": datetime.now().isoformat(timespec="seconds")})
        return self.send_json({"message": "Citizen deleted. Undo is available.",
                               "citizen": citizen})

    # -- feature handlers ----------------------------------------------
    def handle_search(self, query_text, method, field):
        if field not in ("full_name", "cnic", "family_id", "father_name"):
            return self.send_json({"error": "field must be full_name, cnic, family_id or father_name"}, 400)
        if not query_text:
            return self.send_json({"error": "q is required"}, 400)
        citizens = citizens_linked_list().to_list()
        key = lambda c: c[field]
        if method == "binary":
            sorted_citizens = sorted(citizens, key=lambda c: str(key(c)).lower())
            result = binary_search(sorted_citizens, query_text, key=key)
            matches = [result["item"]] if result["found"] else []
            note = "Binary search needs sorted data + exact match"
        elif method == "linear":
            result = linear_search_contains(citizens, query_text, key=key)
            matches = result["matches"]
            note = "Linear search scans every record, partial match allowed"
        else:
            return self.send_json({"error": "method must be linear or binary"}, 400)
        return self.send_json({"method": method, "field": field, "query": query_text,
                               "matches": matches, "comparisons": result["comparisons"],
                               "steps": result["steps"], "complexity": COMPLEXITY[method],
                               "note": note})

    def handle_citizen_sort(self, algorithm, field):
        if algorithm not in ALGORITHMS:
            return self.send_json({"error": f"algorithm must be one of {list(ALGORITHMS)}"}, 400)
        if field not in ("full_name", "cnic", "dob", "family_id"):
            return self.send_json({"error": "field must be full_name, cnic, dob or family_id"}, 400)
        citizens = citizens_linked_list().to_list()
        result = ALGORITHMS[algorithm](citizens, key=lambda c: str(c[field]).lower())
        return self.send_json({"algorithm": algorithm, "field": field,
                               "complexity": COMPLEXITY[algorithm],
                               "comparisons": result["comparisons"],
                               "swaps": result["swaps"], "steps": result["steps"],
                               "citizens": result["sorted"]})

    def handle_generate_token(self, data):
        name = str(data.get("citizen_name") or "").strip()
        service = str(data.get("service") or "").strip()
        category = str(data.get("category") or "normal").strip().lower()
        cnic = str(data.get("cnic") or "").strip() or None
        errors = []
        if not name:
            errors.append("citizen_name is required")
        if not service:
            errors.append("service is required")
        if category not in PRIORITY_LEVELS:
            errors.append(f"category must be one of {list(PRIORITY_LEVELS)}")
        if cnic and not CNIC_RE.match(cnic):
            errors.append("cnic must be in format 35202-1234567-1")
        if errors:
            return self.send_json({"errors": errors}, 422)
        conn = db.get_connection()
        count = conn.execute("SELECT COUNT(*) FROM tokens").fetchone()[0]
        prefix = {"emergency": "E", "senior": "S", "disabled": "D"}.get(category, "A")
        token_number = f"{prefix}-{count + 1:03d}"
        cursor = conn.execute(
            "INSERT INTO tokens (token_number, citizen_name, cnic, service, category) "
            "VALUES (?, ?, ?, ?, ?)", (token_number, name, cnic, service, category))
        conn.commit()
        row = conn.execute("SELECT * FROM tokens WHERE id = ?",
                           (cursor.lastrowid,)).fetchone()
        conn.close()
        token = dict(row)
        token_queue.push(token, category)
        if category == "normal":
            normal_queue.enqueue(token)
        waiting = token_queue.to_sorted_list()
        position = next(i + 1 for i, t in enumerate(waiting)
                        if t["id"] == token["id"])
        return self.send_json({"message": f"Token {token_number} generated",
                               "token": token, "position_in_queue": position,
                               "waiting_count": len(token_queue)}, 201)

    def handle_call_next(self):
        token = token_queue.pop()
        if token is None:
            return self.send_json({"message": "Queue is empty, no token to call",
                                   "called": None})
        conn = db.get_connection()
        conn.execute("UPDATE tokens SET status='called', "
                     "called_at=datetime('now') WHERE id = ?", (token["id"],))
        conn.commit()
        row = conn.execute("SELECT * FROM tokens WHERE id = ?",
                           (token["id"],)).fetchone()
        conn.close()
        if token["category"] == "normal" and not normal_queue.is_empty():
            normal_queue.dequeue()
        return self.send_json({"message": f"Now serving token {token['token_number']}",
                               "called": dict(row),
                               "waiting_count": len(token_queue),
                               "next": token_queue.peek()})

    def handle_undo(self):
        entry = undo_stack.pop()
        if entry is None:
            return self.send_json({"message": "Nothing to undo, stack is empty",
                                   "undone": None})
        action, snapshot = entry["action"], entry["snapshot"]
        if action == "add":        # undo add  -> delete the record
            db.delete_citizen(snapshot["id"])
            message = f"Undid registration of {snapshot['full_name']}"
        elif action == "delete":   # undo delete -> restore record
            db.restore_citizen(snapshot)
            message = f"Restored deleted citizen {snapshot['full_name']}"
        else:                      # undo update -> restore old values
            db.update_citizen(snapshot["id"], clean_citizen(snapshot))
            message = f"Reverted update of {snapshot['full_name']}"
        return self.send_json({"message": message,
                               "undone": public_undo_entry(entry),
                               "stack_size": len(undo_stack)})

    def handle_family_tree(self, family_id):
        members = [c for c in db.all_citizens() if c["family_id"] == family_id]
        if not members:
            return self.send_json({"error": "family not found"}, 404)
        roots = build_family_tree(members)
        return self.send_json({
            "family_id": family_id,
            "members": len(members),
            "generations": max(height(r) for r in roots),
            "tree": [r.to_dict() for r in roots],
            "preorder": [c["full_name"] for r in roots for c in preorder(r)],
            "level_order": [c["full_name"] for r in roots for c in level_order(r)],
            "structure": "Tree (parent -> children)"})

    def handle_stats(self):
        citizens = db.all_citizens()
        conn = db.get_connection()
        tokens_waiting = conn.execute(
            "SELECT COUNT(*) FROM tokens WHERE status='waiting'").fetchone()[0]
        tokens_called = conn.execute(
            "SELECT COUNT(*) FROM tokens WHERE status='called'").fetchone()[0]
        conn.close()
        ages = [age_of(c["dob"]) for c in citizens]
        return self.send_json({
            "total_citizens": len(citizens),
            "male": sum(1 for c in citizens if c["gender"] == "Male"),
            "female": sum(1 for c in citizens if c["gender"] == "Female"),
            "other": sum(1 for c in citizens if c["gender"] == "Other"),
            "total_families": len({c["family_id"] for c in citizens}),
            "children_under_18": sum(1 for a in ages if a < 18),
            "adults_18_59": sum(1 for a in ages if 18 <= a < 60),
            "seniors_60_plus": sum(1 for a in ages if a >= 60),
            "average_age": round(sum(ages) / len(ages), 1) if ages else 0,
            "tokens_waiting": tokens_waiting,
            "tokens_served": tokens_called,
            "undo_stack_size": len(undo_stack),
            "note": "All statistics computed live from stored records"})

    def handle_algorithm_run(self, data):
        """Algorithms Lab: run any sort/search on numbers or citizen names."""
        algorithm = str(data.get("algorithm") or "").lower()
        values = data.get("values")
        if values is None:  # default: citizen names from database
            values = [c["full_name"] for c in db.all_citizens()]
            source = "citizen names from database"
        else:
            source = "custom input"
            if not isinstance(values, list) or not values:
                return self.send_json({"error": "values must be a non-empty list"}, 400)
            if len(values) > 200:
                return self.send_json({"error": "max 200 values"}, 400)
        if algorithm in ALGORITHMS:
            result = ALGORITHMS[algorithm](values)
            return self.send_json({"algorithm": algorithm, "type": "sorting",
                                   "complexity": COMPLEXITY[algorithm],
                                   "source": source, "input": values,
                                   "output": result["sorted"],
                                   "comparisons": result["comparisons"],
                                   "swaps": result["swaps"],
                                   "steps": result["steps"]})
        if algorithm in ("linear", "binary"):
            target = data.get("target")
            if target is None or str(target) == "":
                return self.send_json({"error": "target is required for searching"}, 400)
            if algorithm == "binary":
                ordered = sorted(values, key=lambda v: str(v).lower())
                result = binary_search(ordered, target)
                return self.send_json({"algorithm": algorithm, "type": "searching",
                                       "complexity": COMPLEXITY[algorithm],
                                       "source": source, "input": values,
                                       "sorted_input": ordered, "target": target,
                                       "found": result["found"],
                                       "index": result["index"],
                                       "comparisons": result["comparisons"],
                                       "steps": result["steps"]})
            result = linear_search(values, target)
            return self.send_json({"algorithm": algorithm, "type": "searching",
                                   "complexity": COMPLEXITY[algorithm],
                                   "source": source, "input": values,
                                   "target": target, "found": result["found"],
                                   "index": result["index"],
                                   "comparisons": result["comparisons"],
                                   "steps": result["steps"]})
        return self.send_json({"error": "algorithm must be bubble, selection, "
                                        "insertion, merge, quick, linear or binary"}, 400)


def main():
    db.init_db(seed=True)
    load_waiting_tokens()
    port = int(os.environ.get("PORT", "8000"))
    server = ThreadingHTTPServer(("0.0.0.0", port), Handler)
    print("Application is starting...")
    print(f"Your link is ready: http://localhost:{port}")
    print("Demo data only. Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
