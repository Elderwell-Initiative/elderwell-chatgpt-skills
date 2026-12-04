#!/usr/bin/env python3
"""Structural CSS 0.2.0–0.3.0 checks; not psychological or storage verification."""
import argparse
import re
import sys
from pathlib import Path

REQUIRED = (
    'Metadata and setup', 'Band calibration', 'Inception baseline',
    'Tension map', 'Current state', 'Session history', 'Change log',
    'Preparation verification',
)
CURRENT = ('Current state', 'Tension map', 'Meaning hypotheses — current')
SUPPORTED = (('0.2.0', '1.0'), ('0.2.1', '1.1'), ('0.2.2', '1.2'), ('0.2.3', '1.2'), ('0.2.4', '1.2'), ('0.2.5', '1.2'), ('0.3.0', '1.2'))
HISTORICAL_SCHEMA = '1.2'
PERSONHOOD_PAIR = ('0.3.0', '1.2')
PERSONHOOD_FIELDS = (
    'Personality', 'Relational participation', 'Defining interactions',
    'Ordinary context', "Client's present purpose", 'Pressure sequence',
    'Exception', 'Initial possibilities for movement',
)
EXPERIENCE_FIELDS = (
    'Current experiential state and relational conditions',
    'Observed recognition, expression, reconsideration or choice',
    'Remaining uncertainties, stable features and external limits',
    'Evidenced relational adaptation', 'Simulation drift and continuity repair',
)
SCOPES = ('Standard case scope', 'Historical harm included', 'Specified historical theme')
HARM_FIELDS = (
    'Selected scope', 'History and timing', 'Evidential status', 'Life since',
    'Current circumstances', 'Client knowledge, appraisal and language',
    'Possible relevance and limits', 'Participation and boundaries', 'Disclosure state',
)
BASELINE = (
    'Person and ordinary life', 'Established facts and timeline', 'Relationships',
    'Concrete experiences', 'Presenting concern and practical circumstances',
    'Emotional, behavioural and coping patterns', 'Capacities and participation',
    'Knowledge, beliefs and initial disclosure', 'Safety and protective factors',
    'Reasonable directions and independent consequences',
)


def sections(text):
    """Return ordered (heading, exact body, exact block) level-two sections."""
    matches = list(re.finditer(r'^## ([^\r\n]+)\r?\n', text, re.M))
    return [(m.group(1).strip(), text[m.end():matches[i + 1].start() if i + 1 < len(matches) else len(text)],
             text[m.start():matches[i + 1].start() if i + 1 < len(matches) else len(text)])
            for i, m in enumerate(matches)]


def bodies(text, heading):
    return [body for name, body, _ in sections(text) if name == heading]


def field(text, name):
    metadata = bodies(text, 'Metadata and setup')
    match = re.search(r'^- ' + re.escape(name) + r':[^\S\r\n]*([^\r\n]*)\r?$',
                      metadata[0] if metadata else '', re.M)
    return match.group(1).strip() if match else ''


def subsection(body, heading):
    pattern = r'^### ' + re.escape(heading) + r'[^\S\r\n]*\r?\n(.*?)(?=^### |\Z)'
    return re.findall(pattern, body, re.M | re.S)


def required_bullets(text, labels, context):
    errors = []
    for label in labels:
        pattern = r'^- ' + re.escape(label) + r':([^\r\n]*)'
        values = re.findall(pattern, text, re.M)
        if len(values) != 1 or not values[0].strip() or values[0].strip().startswith('['):
            errors.append(context + ': missing, empty, duplicate or unfilled field: ' + label)
    return errors


def validate_personhood(initial, current, couples):
    errors = []
    profiles = subsection(initial, 'Personhood baseline (inception)')
    if len(profiles) != 1:
        errors.append('Require exactly one Personhood baseline (inception) subsection')
    elif couples:
        partners = re.split(r'^#### ([^\r\n]+)\r?\n', profiles[0], flags=re.M)
        if len(partners) != 5 or len({name.strip().casefold() for name in partners[1::2]}) != 2:
            errors.append('Couples require two distinctly named partner profiles under Personhood baseline')
        else:
            if partners[0].strip():
                errors.append('Put couple baseline material inside the two partner profiles')
            for name, profile in zip(partners[1::2], partners[2::2]):
                errors.extend(required_bullets(profile, PERSONHOOD_FIELDS, name))
    else:
        errors.extend(required_bullets(profiles[0], PERSONHOOD_FIELDS, 'Personhood baseline'))
    experience = subsection(current, 'Evolving experience')
    if len(experience) != 1:
        errors.append('Require exactly one Evolving experience subsection in Current state')
    else:
        errors.extend(required_bullets(experience[0], EXPERIENCE_FIELDS, 'Evolving experience'))
    return errors


def validate(text, saved=False, baseline=None):
    errors = []
    version, schema = field(text, 'CSS version'), field(text, 'Schema version')
    modern = (version, schema) in SUPPORTED[1:]
    historical = (version, schema) in SUPPORTED and schema == HISTORICAL_SCHEMA
    if (version, schema) not in SUPPORTED:
        errors.append('Supported CSS/schema pairs: ' + ', '.join('/'.join(pair) for pair in SUPPORTED))
    for heading in REQUIRED + (('Meaning hypotheses — current',) if modern else ()):
        found = bodies(text, heading)
        if not found or not all(body.strip() for body in found):
            errors.append('Missing or empty section: ' + heading)
        # Multiple authoritative or structural sections are ambiguous, even in legacy files.
        if len(found) > 1:
            errors.append('Duplicate section: ' + heading)
    initial = bodies(text, 'Inception baseline')
    for heading in BASELINE:
        match = re.search(r'^### ' + re.escape(heading) + r'\s*\n(.*?)(?=^#{2,3} |\Z)',
                          initial[0] if initial else '', re.M | re.S)
        if not match or not match.group(1).strip():
            errors.append('Missing or empty baseline section: ' + heading)
    for key in ('Case ID', 'Created', 'Revision', 'Baseline provenance', 'Lifecycle', 'Last checkpoint', 'Discovery conditions'):
        if not field(text, key):
            errors.append('Missing metadata: ' + key)
    metadata = bodies(text, 'Metadata and setup')
    for key in ('CSS version', 'Schema version', 'Case ID', 'Revision', 'Selected level', 'Format', 'Last checkpoint', 'State checkpoint', 'Content scope', 'Historical theme', 'Content exclusions'):
        if metadata and len(re.findall(r'^- ' + re.escape(key) + ':', metadata[0], re.M)) > 1:
            errors.append('Duplicate metadata: ' + key)
    if (version, schema) == PERSONHOOD_PAIR:
        current = bodies(text, 'Current state')
        errors.extend(validate_personhood(
            initial[0] if initial else '', current[0] if current else '',
            couples=field(text, 'Format') == 'Couples',
        ))
    if historical:
        scope = field(text, 'Content scope')
        if scope not in SCOPES:
            errors.append('Invalid or missing Content scope')
        for key in ('Historical theme', 'Content exclusions'):
            if not field(text, key):
                errors.append('Missing metadata: ' + key)
        history = list(re.finditer(
            r'^### Historical adversity and harm[^\S\r\n]*\r?\n(.*?)(?=^#{2,3} |\Z)',
            initial[0] if initial else '', re.M | re.S))
        if len(history) != 1 or not history[0].group(1).strip():
            errors.append('Require exactly one nonempty Historical adversity and harm baseline section')
        elif scope in SCOPES[1:]:
            history_body = history[0].group(1)
            for label in HARM_FIELDS:
                rows = re.findall(r'^\|\s*' + re.escape(label) + r'\s*\|([^\r\n]*)$', history_body, re.M)
                if len(rows) != 1 or not rows[0].strip().strip('|').strip():
                    errors.append('Missing, empty or duplicate history field: ' + label)
        theme = field(text, 'Historical theme')
        if scope in SCOPES[1:] and re.fullmatch(r'none(?: at inception)?|n/a|not applicable|unknown', theme, re.I):
            errors.append('Selected history requires a named historical theme')
        if scope == SCOPES[0] and theme != 'None':
            errors.append('Standard case scope requires Historical theme: None')
    if field(text, 'Selected level') not in ('Beginner', 'Developing', 'Advanced', 'Integrated'):
        errors.append('Invalid selected level')
    if field(text, 'Format') not in ('Individual', 'Couples'):
        errors.append('Invalid format')
    if field(text, 'Format') == 'Couples' and field(text, 'Selected level') not in ('Advanced', 'Integrated'):
        errors.append('Couples require Advanced or Integrated')
    revision = field(text, 'Revision')
    if not re.fullmatch(r'[0-9]+', revision) or int(revision) < 1:
        errors.append('Revision must be a positive integer')
    if field(text, 'Lifecycle') not in ('active', 'paused', 'open for re-entry', 'closed'):
        errors.append('Invalid lifecycle')
    if saved and (not field(text, 'Record identity') or re.search(r'pending|after save|not yet|\[', field(text, 'Record identity'), re.I)):
        errors.append('Saved record requires an actual record identity')
    if modern:
        checkpoint = field(text, 'State checkpoint')
        if not checkpoint:
            errors.append('Missing metadata: State checkpoint')
        elif checkpoint != field(text, 'Last checkpoint'):
            errors.append('State checkpoint must equal Last checkpoint')
        elif not any(checkpoint in body for body in bodies(text, 'Current state')):
            errors.append('Current state must contain the exact State checkpoint string')
    if re.search(r'\b(?:TODO|TBD)\b|\[(?:Name|unique stable ID|date|specific concern|concrete fact|usable incident)[^\]]*\]', text):
        errors.append('Unfilled template placeholders')
    # F/P/E definitions can be added in later history. T/M definitions belong to
    # their authoritative current sections; historical snapshots reuse those IDs.
    ids = []
    for heading, body, _ in sections(text):
        allowed = 'FPE' + ('T' if heading == 'Tension map' else '') + ('M' if heading == 'Meaning hypotheses — current' else '')
        ids.extend(re.findall(r'^\|\s*([' + allowed + r']\d+)\s*\|', body, re.M))
    if len(ids) != len(set(ids)):
        errors.append('Duplicate fact/person/incident/tension/meaning IDs')
    for prefix in 'FPET':
        if not any(item.startswith(prefix) for item in ids):
            errors.append('Missing ' + prefix + ' definitions')
    # Mask complete session turns and shorthand such as S01-T01/T03/T05 first.
    # Bare T03 elsewhere still refers to a tension, and must resolve.
    references_text = re.sub(r'\bS\d+-T\d+(?:/T\d+)*\b', '', text)
    references = set(re.findall(r'\b[FPETM]\d+\b', references_text))
    undefined = references - set(ids)
    if undefined:
        errors.append('Undefined IDs: ' + ', '.join(sorted(undefined)))
    if baseline is not None:
        if initial != bodies(baseline, 'Inception baseline'):
            errors.append('Inception baseline changed; append changes outside the baseline')
        if field(baseline, 'Selected level') != field(text, 'Selected level'):
            errors.append('Selected level changed within the case')
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('record', type=Path)
    parser.add_argument('--saved', action='store_true', help='Require a recorded persistent identity')
    parser.add_argument('--baseline', type=Path, help='Compare the immutable baseline and level with an earlier checkpoint')
    args = parser.parse_args()
    try:
        previous = args.baseline.read_bytes().decode('utf-8') if args.baseline else None
        errors = validate(args.record.read_bytes().decode('utf-8'), args.saved, previous)
    except (OSError, UnicodeError) as exc:
        print(str(exc), file=sys.stderr)
        return 2
    if errors:
        print('\n'.join(errors), file=sys.stderr)
        return 1
    print('Structural checks passed. Semantic preparation and durable save verification still required.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
