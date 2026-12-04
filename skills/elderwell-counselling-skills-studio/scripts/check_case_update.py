#!/usr/bin/env python3
"""Conservative local CSS update guard: previous candidate [optimistic guards].

Session history and Change log bodies must retain their exact existing prefixes.
Other historical/unknown level-two sections must retain their literal blocks.
An intentional migration of one such section requires an appended Change log
line `Migration: <exact old section heading> — <reason and destination>`.
This exception does not permit baseline or canonical append-only history edits.
The guard checks text structure and retention, not the truth/completeness of logs,
psychological fidelity, concurrent remote writes, or durable host storage. Use a
host version guard and read back the saved host record separately.
"""
import argparse
import hashlib
import re
import sys
from pathlib import Path

from validate_case_record import HISTORICAL_SCHEMA, PERSONHOOD_PAIR, REQUIRED, SUPPORTED, bodies, field, sections, validate


def check_update(previous, candidate, expected_revision=None):
    errors = ['Candidate: ' + error for error in validate(candidate)]
    # Do not reject a legacy source merely because its old current summary is
    # stale. The candidate must pass structural validation in its declared schema.
    for key in ('Case ID', 'Selected level', 'Format'):
        if not field(previous, key) or field(previous, key) != field(candidate, key):
            errors.append(key + ' changed or missing')
    if field(previous, 'Lifecycle') == 'closed' and field(candidate, 'Lifecycle') != 'closed':
        errors.append('A closed case must not be reopened')
    identity = field(previous, 'Record identity')
    pending_identity = re.search(r'pending|after save|not yet|\[|^(?:none|unset|unknown|not saved|unsaved)$', identity, re.I)
    if identity and not pending_identity and identity != field(candidate, 'Record identity'):
        errors.append('Established Record identity changed or missing')
    previous_schema = (field(previous, 'CSS version'), field(previous, 'Schema version'))
    candidate_schema = (field(candidate, 'CSS version'), field(candidate, 'Schema version'))
    if previous_schema in SUPPORTED and candidate_schema in SUPPORTED:
        if SUPPORTED.index(candidate_schema) < SUPPORTED.index(previous_schema):
            errors.append('CSS/schema downgrade is not permitted')
        if candidate_schema == PERSONHOOD_PAIR and previous_schema != candidate_schema:
            errors.append('Earlier cases retain their version; start a new case for the 0.3.0 personhood baseline')
        if previous_schema[1] != HISTORICAL_SCHEMA and candidate_schema[1] == HISTORICAL_SCHEMA:
            errors.append('Legacy cases retain their schema; use a new case for schema 1.2')
    if previous_schema in SUPPORTED and previous_schema[1] == HISTORICAL_SCHEMA:
        for key in ('Content scope', 'Historical theme'):
            if field(previous, key) != field(candidate, key):
                errors.append(key + ' changed within the case')
        old_exclusions = field(previous, 'Content exclusions')
        new_exclusions = field(candidate, 'Content exclusions')
        if not old_exclusions or not (new_exclusions == old_exclusions or new_exclusions.startswith(old_exclusions + '; ')):
            errors.append('Content exclusions must preserve their previous exact value, appending restrictions only')
    old_revision, new_revision = field(previous, 'Revision'), field(candidate, 'Revision')
    if not re.fullmatch(r'[0-9]+', old_revision) or int(old_revision) < 1:
        errors.append('Previous revision must be a positive integer')
    else:
        if expected_revision is not None and int(old_revision) != expected_revision:
            errors.append('Previous revision does not match --expected-revision')
        if not re.fullmatch(r'[0-9]+', new_revision) or int(new_revision) <= int(old_revision):
            errors.append('Candidate revision must increase')
    old_baseline = [block for heading, _, block in sections(previous) if heading == 'Inception baseline']
    new_baseline = [block for heading, _, block in sections(candidate) if heading == 'Inception baseline']
    if len(old_baseline) != 1 or old_baseline != new_baseline:
        errors.append('Inception baseline must be retained identically')
    additions = {}
    for heading in ('Session history', 'Change log'):
        old, new = bodies(previous, heading), bodies(candidate, heading)
        if len(old) != 1 or len(new) != 1 or not new[0].startswith(old[0]):
            errors.append(heading + ' must preserve its entire exact previous payload as a prefix')
        else:
            additions[heading] = new[0][len(old[0]):]
    log_addition = additions.get('Change log', '')
    if not log_addition.strip():
        errors.append('Update requires an appended Change log entry; divergence cannot be unlogged')
    elif not re.search(r'\brevision\s+' + re.escape(new_revision) + r'\b', log_addition, re.I):
        errors.append('Appended Change log must identify candidate revision ' + new_revision)
    # Legacy files may carry the bulk of history under arbitrary headings after
    # Preparation verification. Never infer that only Session history is history.
    known = set(REQUIRED) | {'Meaning hypotheses — current'}
    candidate_blocks = [block for _, _, block in sections(candidate)]
    for heading, _, block in sections(previous):
        if heading in known:
            continue
        if block in candidate_blocks:
            candidate_blocks.remove(block)
            continue
        migration = re.search(r'^\s*(?:-\s*)?Migration:\s*' + re.escape(heading)
                              + r'\s+—\s*\S[^\r\n]*$', log_addition, re.M)
        if not migration:
            errors.append('Historical section changed or lost without explicit migration: ' + heading)
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('previous', type=Path)
    parser.add_argument('candidate', type=Path)
    parser.add_argument('--expected-sha256', help='SHA-256 of the exact previous file bytes')
    parser.add_argument('--expected-revision', type=int, help='Expected previous integer revision')
    args = parser.parse_args()
    try:
        old_bytes = args.previous.read_bytes()
        candidate = args.candidate.read_bytes().decode('utf-8')
        previous = old_bytes.decode('utf-8')
    except (OSError, UnicodeError) as exc:
        print(str(exc), file=sys.stderr)
        return 2
    errors = []
    if args.expected_sha256 and hashlib.sha256(old_bytes).hexdigest().lower() != args.expected_sha256.lower():
        errors.append('Previous bytes do not match --expected-sha256')
    errors.extend(check_update(previous, candidate, args.expected_revision))
    if errors:
        print('\n'.join(errors), file=sys.stderr)
        return 1
    print('Local update checks passed. Host version guard and durable save/readback remain required.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
