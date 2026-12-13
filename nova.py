import json
import argparse


def plan(character, voice, scenes):
    if not character.strip() or not voice.strip() or not scenes or any(not s.strip() for s in scenes):
        raise ValueError('Character, voice and scenes are required')
    return {'version': 1, 'character': character, 'voice': voice, 'scenes': [{'id': i, 'prompt': f'Keep character consistent: {character}. Voice: {voice}. Scene: {s}'} for i, s in enumerate(scenes, 1)]}


if __name__ == '__main__':
    p = argparse.ArgumentParser(description='Nova Video scene planner')
    p.add_argument('--character', required=True)
    p.add_argument('--voice', required=True)
    p.add_argument('scenes', nargs='+')
    a = p.parse_args()
    print(json.dumps(plan(a.character, a.voice, a.scenes), ensure_ascii=False, indent=2))
