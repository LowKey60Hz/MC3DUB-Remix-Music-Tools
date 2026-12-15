"""Windows HostFS path adapter for the existing music engines.

Only directory junctions and private processing state are created here. No ELF,
archives, or game assets are copied or rewritten when opening a workspace.
"""
import hashlib
import os
from pathlib import Path

PROFILES = {
    '95a8487723c740edaa996f010404c9491e1fce6688dd8d8437e529c4c135b42b': 'Base game HostFS',
    '73b7b9eb23ffa054784ee46f9b0eddaaf1bddff25e56b62ec79c223b072b44ac': 'VIP v1.1-A HostFS',
    '9399b9808da1687f4973bf121dc85f7faef3750b578ce1aebd9e6db39a3f6ff3': 'VIP v2.0-A HostFS',
    'd2bf6234e2610d107449b89a616954a9bff5a788738fb3aa4bcf44d8a409d10e': 'VIP v2.0-B HostFS',
    '5bdf0311b6e709f55ad33a1f7944e9fb0dff0f9d5479cba5ce4478334d06b697': 'VIP v2.0-C HostFS',
}
GUIDANCE = 'Return to the main menu before making music changes, then re-enter free roam when finished.'


def inspect_hostfs(folder):
    folder = Path(folder).resolve(strict=True)
    elf = folder / 'SLUS-21355.ELF'
    if not elf.is_file():
        raise ValueError('Select the HostFS game folder containing SLUS-21355.ELF and ASSETS.')
    digest = hashlib.sha256(elf.read_bytes()).hexdigest()
    if digest not in PROFILES:
        raise ValueError('This HostFS ELF is not a recognized base, VIP v1.1-A, VIP v2.0-A, VIP v2.0-B, or VIP v2.0-C version.')
    assets = folder / 'assets'
    required = ['fonts/mcstrings02.strtbl', 'fonts/mcstrings08.strtbl']
    required += [f'audio/loadscreen/{slot}.raw' for slot in range(1, 19)]
    required += [f'tune/audio/playlist/city/{city}/music/frontend.play'
                 for city in ('atlanta', 'detroit', 'sd', 'tokyo')]
    required += ['tune/audio/playlist/city/sd/music/sd.play']
    for city in ('atlanta', 'detroit', 'sd', 'tokyo'):
        required += [f'tune/audio/playlist/city/{city}/music/{name}' for name in (
            f'{city}.play', 'raceeditor.play', 'garage.play',
            'dance_hall_race_music.play', 'drums_bass_race_music.play',
            'rap_race_music.play', 'pop_race_music.play', 'techno_race_music.play')]
    for rel in required:
        path = assets / rel
        if not path.is_file() or not path.resolve().is_relative_to(folder):
            raise ValueError('HostFS workspace is incomplete or contains external links: ' + rel)
    for genre in ('Dancehall', 'Drum_N_Bass', 'HipHop', 'Instrumental', 'Rock', 'Techno', 'Win_Lose'):
        path = assets / 'audio/streams/music' / genre
        if not path.is_dir() or not path.resolve().is_relative_to(folder):
            raise ValueError('Missing HostFS music folder: ' + genre)
    return folder, PROFILES[digest], digest


def _junction(link, target):
    target = target.resolve(strict=True)
    if os.path.lexists(link):
        if not link.is_junction() or link.resolve() != target:
            raise ValueError('Unexpected adapter path; refusing to replace: ' + str(link))
        return
    import _winapi
    _winapi.CreateJunction(str(target), str(link))


def open_hostfs(folder, project):
    folder, label, digest = inspect_hostfs(folder)
    project = Path(project).resolve(strict=True)
    # Keep separate histories for each folder and executable revision. Never use
    # ISO cleanup against these links, and never recursively remove this adapter.
    key = hashlib.sha256((str(folder).casefold() + digest).encode()).hexdigest()[:24]
    root = project / '.hostfs_workspaces' / key
    root.mkdir(parents=True, exist_ok=True)
    (root / 'STREAMS').mkdir(exist_ok=True)
    _junction(root / 'ASSETS', folder / 'assets')
    _junction(root / 'STREAMS/Music', folder / 'assets/audio/streams/music')
    for name in ('supporting_tools', 'Custom Music', 'Loading Music'):
        _junction(root / name, project / name)
    return root, folder, label
