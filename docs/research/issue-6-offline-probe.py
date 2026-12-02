"""Reproduce the YouTube boundary with synthetic jobs and sealed transports."""
import argparse
import json
from pathlib import Path
from subprocess import CompletedProcess
import sys
import time
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'video-loop/work/profile/hooks'))

if sys.platform == 'win32':
    # The POSIX hook uses flock; this harness has one process and a fresh jobs directory.
    sys.modules['fcntl'] = SimpleNamespace(LOCK_EX=2, LOCK_NB=4, LOCK_UN=8, flock=lambda *_: None)

import apify_ig_fallback as apify
import brightdata_ig_fallback as bright
import video_evidence as evidence
import video_recovery as recovery
import video_takeaway_cascade as cascade

CASES = [
    ('speech', 'https://www.youtube.com/watch?v=NnxSpeech01', 4, 6, 'Turn the dial to twenty.'),
    ('visual_observation', 'https://www.youtube.com/watch?v=NnxVisual01', 11, 11, 'Green lamp turns on.'),
]


def deny_io(event, args):
    if event.startswith(('socket.', 'subprocess.')) or event in {'os.system', 'os.startfile', 'os.spawn'}:
        raise AssertionError(f'Unexpected external IO: {event}')


def exercise(jobs, kind, url, start, end, label):
    job = jobs / kind
    job.mkdir()
    identity = evidence.identity(url)
    evidence.atomic_json(job / 'source.info.json', {'webpage_url': url, 'id': identity['id'], 'duration': 20})
    if kind == 'speech':
        evidence.atomic_json(job / 'transcript.json', {'segments': [{'text': label, 'start': start, 'end': end}]})
    else:
        evidence.atomic_json(job / 'visual.json', [{'timestamp': start, 'visual_summary': label}])

    def sealed_stage(args, deadline, **kwargs):
        if '--fetch' in args:
            assert args[3] == url, args
            result = recovery.metered_fetch(url, Path(args[5]), deadline, jobs)
            return CompletedProcess(args, int(not result['ok']), json.dumps(result))
        assert Path(args[1]).name == 'enrich_cached_video.py' or '--refresh' in args, args
        return CompletedProcess(args, 1, '{"ok":false,"reason":"offline_media_unavailable"}')

    with (
        patch.object(cascade, 'run', side_effect=sealed_stage),
        patch.object(cascade, 'search', return_value=[]),
        patch.object(cascade, 'recover_original', return_value=False),
        patch.dict('os.environ', {'NINAX_DISABLE_METERED_FETCH': '0'}),
        patch.object(bright, 'token', side_effect=AssertionError('Bright Data credentials reached')) as bright_token,
        patch.object(apify, 'token', side_effect=AssertionError('Apify credentials reached')) as apify_token,
        patch.object(bright, 'http_json', side_effect=AssertionError('Bright Data transport reached')) as bright_http,
        patch.object(apify, 'api', side_effect=AssertionError('Apify transport reached')) as apify_http,
    ):
        result = cascade.cascade(url)
        doc = result['evidence']
        stage = next(x for x in doc['recovery']['attempts'] if x['stage'] == 'single_metered_fetch')
        assert stage['status'] == 'failed' and stage['reason'] == 'metered_source_not_supported', stage
        assert not result['ok'] and doc['source'] == identity and doc['evidence_status'] == 'partial', doc
        assert 'full_media_missing' in doc['gaps'] and doc['recovery']['remote_task'] == {}, doc
        item, = doc['items']
        assert (item['kind'], item['source_url'], item['start'], item['end']) == (kind, url, start, end), item
        grant = jobs / 'grant.json'
        try:
            recovery.authorize_metered_fetch(url, grant, time.monotonic() + 2)
        except ValueError as exc:
            assert str(exc) == 'metered_source_not_supported', exc
        else:
            raise AssertionError('YouTube authorization must be denied')
        assert not grant.exists()
        credential_calls = bright_token.call_count + apify_token.call_count
        transport_calls = bright_http.call_count + apify_http.call_count
        assert credential_calls == transport_calls == 0

    return {
        'source': doc['source'], 'local_item': item, 'evidence_status': doc['evidence_status'], 'gaps': doc['gaps'],
        'cascade_stages': [{k: x.get(k) for k in ('stage', 'status', 'reason')} for x in doc['recovery']['attempts']],
        'grant_denied': True, 'remote_task': doc['recovery']['remote_task'],
        'provider_credential_calls': credential_calls, 'provider_transport_calls': transport_calls,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--scratch', required=True, type=Path, help='Existing empty writable directory outside the repo')
    args = parser.parse_args()
    jobs = args.scratch.resolve()
    if not jobs.is_dir() or any(jobs.iterdir()):
        parser.error('--scratch must be an existing empty directory')
    sys.addaudithook(deny_io)
    with patch.object(evidence, 'JOBS', jobs), patch.object(cascade, 'JOBS', jobs):
        receipts = [exercise(jobs, *case) for case in CASES]
    print(json.dumps({
        'result': 'PASS', 'synthetic': True, 'provider_native_calls': 0,
        'windows_flock_shim': sys.platform == 'win32', 'cases': receipts,
    }, indent=2))


if __name__ == '__main__':
    main()
