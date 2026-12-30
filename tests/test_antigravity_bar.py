import importlib.machinery
import importlib.util
import json
import os
import tempfile
import unittest
from pathlib import Path

from PIL import Image

os.environ['ANTIGRAVITY_BAR_IMPORT_ONLY'] = '1'

BIN_PATH = Path(__file__).resolve().parent.parent / 'antigravity-bar'
loader = importlib.machinery.SourceFileLoader('antigravity_bar_mod', str(BIN_PATH))
spec = importlib.util.spec_from_loader(loader.name, loader)
mod = importlib.util.module_from_spec(spec)
loader.exec_module(mod)


class TestAntigravityBarCore(unittest.TestCase):
    def test_parse_models_output_groups_efforts(self):
        sample = (
            'Fetching available models...\n'
            'gemini-4-neon-high\tGemini Neon (High)\n'
            'gemini-4-neon-medium\tGemini Neon (Medium)\n'
            'gemini-4-neon-low\tGemini Neon (Low)\n'
            'gemini-pro-orchestrator-neon\tOrchestrator (Neon)\n'
        )
        items = mod.parse_models_output(sample)
        self.assertEqual([i['label'] for i in items], ['Gemini Neon', 'Orchestrator (Neon)'])
        self.assertEqual(items[0]['id'], 'gemini-4-neon-medium')
        self.assertEqual(items[0]['variants']['high'], 'gemini-4-neon-high')
        self.assertEqual(items[1]['id'], 'gemini-pro-orchestrator-neon')

    def test_resolve_model_args_prefers_matching_variant(self):
        catalog = [
            {
                'id': 'gemini-4-neon-medium',
                'label': 'Gemini Neon',
                'variants': {'low': 'gemini-4-neon-low', 'high': 'gemini-4-neon-high'},
            }
        ]
        self.assertEqual(
            mod.resolve_model_args('Gemini Neon', 'high', catalog),
            ['--model', 'gemini-4-neon-high'],
        )
        self.assertEqual(
            mod.resolve_model_args('Gemini Neon', 'max', catalog),
            ['--model', 'gemini-4-neon-medium', '--effort', 'max'],
        )
        self.assertEqual(mod.resolve_model_args('', 'low', catalog), ['--effort', 'low'])
        self.assertEqual(mod.resolve_model_args('', 'invalid', catalog), [])

    def test_parse_conversations_output_preserves_titles_with_double_spaces(self):
        sample = (
            'ID                                    SIZE      MODIFIED          STATUS  TITLE\n'
            '52f2f69d-62ca-4eda-9834-613d8c402612  9.0 MB    2026-12-30 13:51  active  Chat  com  espacos\n'
            '7d6f471e-ea72-4008-93b2-67af7b86888d  1.9 MB    2026-12-30 11:08  idle    (untitled)\n'
        )
        parsed = mod.parse_conversations_output(sample)
        self.assertEqual(len(parsed), 2)
        self.assertTrue(parsed[0]['active'])
        self.assertEqual(parsed[0]['label'], '● Chat  com  espacos')
        self.assertEqual(parsed[1]['label'], 'Chat 7d6f471e')

    def test_parse_cli_json_handles_non_dict_and_prefixed_warnings(self):
        self.assertIn('error', mod.parse_cli_json('null', '', 0))
        self.assertIn('error', mod.parse_cli_json('[1, 2, 3]', '', 0))
        ok = mod.parse_cli_json('WARN something\n{"conversation_id":"abc","response":"Oi"}\n', '', 0)
        self.assertEqual(ok['response'], 'Oi')
        self.assertEqual(ok['conversation_id'], 'abc')

    def test_parse_stream_event(self):
        ev_init = mod.parse_stream_event('{"event":"init","conversation_id":"cid-1"}')
        self.assertEqual(ev_init, {'kind': 'init', 'conversation_id': 'cid-1'})

        ev_delta = mod.parse_stream_event(
            '{"event":"step_update","step_update":{"conversation_id":"cid-1","step_type":"agent_response","state":"ACTIVE","text_delta":"Olá"}}'
        )
        self.assertEqual(ev_delta['kind'], 'step')
        self.assertEqual(ev_delta['text_delta'], 'Olá')

        ev_res = mod.parse_stream_event('{"event":"result","result":{"conversation_id":"cid-1","response":"Olá!"}}')
        self.assertEqual(ev_res['kind'], 'result')
        self.assertEqual(ev_res['result']['response'], 'Olá!')

        self.assertIsNone(mod.parse_stream_event('not json'))

    def test_extract_recent_transcript_validates_uuid_and_cleans_tags(self):
        self.assertEqual(mod.extract_recent_transcript('../etc/passwd'), [])
        cid = '52f2f69d-62ca-4eda-9834-613d8c402612'
        with tempfile.TemporaryDirectory() as td:
            log_dir = Path(td) / cid / '.system_generated/logs'
            log_dir.mkdir(parents=True)
            lines = [
                json.dumps({'type': 'USER_INPUT', 'content': '<USER_REQUEST>\nOi!\n</USER_REQUEST>'}),
                json.dumps({'type': 'PLANNER_RESPONSE', 'content': 'Olá, como posso ajudar?'}),
            ]
            (log_dir / 'transcript.jsonl').write_text('\n'.join(lines) + '\n', encoding='utf-8')
            msgs = mod.extract_recent_transcript(cid, brain_root=td, limit=4)
            self.assertEqual(msgs, [('Você', 'Oi!'), ('Antigravity', 'Olá, como posso ajudar?')])

    def test_apply_annotations_to_pil_draws_arrow_and_rect(self):
        img = Image.new('RGB', (200, 120), (10, 12, 20))
        out = mod.apply_annotations_to_pil(
            img,
            [
                {'type': 'arrow', 'x1': 0.1, 'y1': 0.2, 'x2': 0.8, 'y2': 0.8},
                {'type': 'rect', 'x1': 0.2, 'y1': 0.2, 'x2': 0.6, 'y2': 0.6},
            ],
        )
        self.assertEqual(out.size, (200, 120))
        self.assertNotEqual(out.tobytes(), img.convert('RGBA').tobytes())

    def test_safe_int(self):
        self.assertEqual(mod.safe_int('42', 10), 42)
        self.assertEqual(mod.safe_int(None, 10), 10)
        self.assertEqual(mod.safe_int('abc', 18), 18)

    def test_resolve_theme_validates_presets(self):
        self.assertEqual(mod.resolve_theme('emerald', 'amber'), 'emerald')
        self.assertEqual(mod.resolve_theme('', 'rose'), 'rose')
        self.assertEqual(mod.resolve_theme('invalid', 'mono'), 'mono')
        self.assertEqual(mod.resolve_theme('bad', 'unknown'), 'neon-blue')


if __name__ == '__main__':
    unittest.main()
