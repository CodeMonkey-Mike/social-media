"""publish_places.py: says which files and folders a publish run works with (cut from run.py, order D3-1)."""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class PublishPlaces:
    out_root: str           # the finished renders, in a folder for each batch
    dest_root: str          # the staged shorts, in a folder for each batch and date
    shorts_json: str        # the posting queue
    progress_json: str      # how far each clip of the batch is

    def unless_given(self, *, out_root: str | None, dest_root: str | None, shorts_json: str | None,
                     progress_json: str | None) -> PublishPlaces:
        """These, but for the ones an option names: that one is taken just as it was given."""
        return PublishPlaces(out_root=out_root or self.out_root, dest_root=dest_root or self.dest_root,
                             shorts_json=shorts_json or self.shorts_json,
                             progress_json=progress_json or self.progress_json)


def places_in_sandbox(sandbox: str, batch_folder: str) -> PublishPlaces:
    """`sandbox`: --test-sandbox, from the current folder."""
    box = os.path.abspath(sandbox)
    return PublishPlaces(out_root=os.path.join(box, "out"), dest_root=os.path.join(box, "shorts-dest"),
                         shorts_json=os.path.join(box, "shorts.json"),
                         progress_json=os.path.join(batch_folder, "progress.json"))


def places_in_repo(repo: Path, batch_folder: str, renders: str) -> PublishPlaces:
    """`renders`: the renders aren't in this repo, so the caller says where they are."""
    return PublishPlaces(out_root=renders, dest_root=str(repo / "schedule-tweets" / "shorts"),
                         shorts_json=str(repo / "schedule-tweets" / "data" / "shorts.json"),
                         progress_json=os.path.join(batch_folder, "progress.json"))
