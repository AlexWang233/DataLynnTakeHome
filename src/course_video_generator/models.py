from __future__ import annotations

from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class HighlightCue:
    start_ratio: float
    end_ratio: float
    target: str
    label: str

    def validate(self) -> None:
        if not 0 <= self.start_ratio <= 1:
            raise ValueError("highlight start_ratio must be between 0 and 1")
        if not 0 <= self.end_ratio <= 1:
            raise ValueError("highlight end_ratio must be between 0 and 1")
        if self.end_ratio <= self.start_ratio:
            raise ValueError("highlight end_ratio must be greater than start_ratio")
        if not self.target.strip():
            raise ValueError("highlight target is required")

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "HighlightCue":
        return cls(
            start_ratio=float(data["start_ratio"]),
            end_ratio=float(data["end_ratio"]),
            target=str(data["target"]),
            label=str(data.get("label", data["target"])),
        )


@dataclass(frozen=True)
class Slide:
    slide_number: int
    title: str
    layout: str
    bullet_points: list[str]
    speaker_script: str
    visual_notes: str = ""
    highlight_cues: list[HighlightCue] = field(default_factory=list)

    def validate(self) -> None:
        if self.slide_number < 1:
            raise ValueError("slide_number must be positive")
        if not self.title.strip():
            raise ValueError("slide title is required")
        if not self.bullet_points:
            raise ValueError("slide must contain at least one bullet point")
        if not self.speaker_script.strip():
            raise ValueError("speaker_script is required")
        for cue in self.highlight_cues:
            cue.validate()

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Slide":
        return cls(
            slide_number=int(data["slide_number"]),
            title=str(data["title"]),
            layout=str(data.get("layout", "title_and_bullets")),
            bullet_points=[str(item) for item in data["bullet_points"]],
            speaker_script=str(data["speaker_script"]),
            visual_notes=str(data.get("visual_notes", "")),
            highlight_cues=[
                HighlightCue.from_dict(item)
                for item in data.get("highlight_cues", [])
            ],
        )


@dataclass(frozen=True)
class CoursePlan:
    course_title: str
    audience: str
    learning_objectives: list[str]
    slides: list[Slide]

    def validate(self) -> None:
        if not self.course_title.strip():
            raise ValueError("course_title is required")
        if not self.slides:
            raise ValueError("course plan must contain at least one slide")
        expected = list(range(1, len(self.slides) + 1))
        actual = [slide.slide_number for slide in self.slides]
        if actual != expected:
            raise ValueError(f"slide numbers must be sequential: expected {expected}, got {actual}")
        for slide in self.slides:
            slide.validate()

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "CoursePlan":
        plan = cls(
            course_title=str(data["course_title"]),
            audience=str(data.get("audience", "")),
            learning_objectives=[str(item) for item in data.get("learning_objectives", [])],
            slides=[Slide.from_dict(item) for item in data["slides"]],
        )
        plan.validate()
        return plan


@dataclass(frozen=True)
class AudioAsset:
    slide_number: int
    path: Path
    duration_seconds: float
    provider: str
    voice: str


@dataclass(frozen=True)
class RunReport:
    output_dir: Path
    course_plan_path: Path
    presentation_path: Path | None
    slide_paths: list[Path]
    audio_paths: list[Path]
    subtitle_path: Path
    provider: str
    llm_provider: str = ""
    tts_provider: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "output_dir": str(self.output_dir),
            "course_plan_path": str(self.course_plan_path),
            "presentation_path": str(self.presentation_path) if self.presentation_path else None,
            "slide_paths": [str(path) for path in self.slide_paths],
            "audio_paths": [str(path) for path in self.audio_paths],
            "subtitle_path": str(self.subtitle_path),
            "provider": self.provider,
            "llm_provider": self.llm_provider or self.provider,
            "tts_provider": self.tts_provider or self.provider,
        }
