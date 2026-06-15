from __future__ import annotations

from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any


VISUAL_TYPES = {
    "none",
    "comparison_table",
    "process_flow",
    "hierarchy",
    "ecosystem",
    "architecture",
    "timeline",
    "ranking",
    "funnel",
    "quadrant",
    "metric_cards",
    "illustration",
}

COMPOSITION_EMPHASIS = {"visual_first", "text_first", "split", "full_canvas"}
COMPOSITION_DENSITY = {"low", "medium", "high"}
SUPPORTING_TEXT_ROLES = {"caption", "side_notes", "callouts", "none"}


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
class CompositionSpec:
    emphasis: str = "visual_first"
    density: str = "medium"
    supporting_text_role: str = "caption"

    def validate(self) -> None:
        if self.emphasis not in COMPOSITION_EMPHASIS:
            raise ValueError(f"composition emphasis {self.emphasis!r} is not supported")
        if self.density not in COMPOSITION_DENSITY:
            raise ValueError(f"composition density {self.density!r} is not supported")
        if self.supporting_text_role not in SUPPORTING_TEXT_ROLES:
            raise ValueError(f"composition supporting_text_role {self.supporting_text_role!r} is not supported")

    @classmethod
    def from_dict(cls, data: dict[str, Any] | None) -> "CompositionSpec":
        if not data:
            return cls()
        return cls(
            emphasis=str(data.get("emphasis", "visual_first")),
            density=str(data.get("density", "medium")),
            supporting_text_role=str(data.get("supporting_text_role", "caption")),
        )


@dataclass(frozen=True)
class VisualSpec:
    type: str = "none"
    title: str = ""
    items: list[str] = field(default_factory=list)
    relationships: list[str] = field(default_factory=list)
    columns: list[str] = field(default_factory=list)
    rows: list[list[str]] = field(default_factory=list)
    metrics: list[dict[str, str]] = field(default_factory=list)
    axes: list[str] = field(default_factory=list)
    note: str = ""

    def validate(self) -> None:
        if self.type not in VISUAL_TYPES:
            raise ValueError(f"visual type {self.type!r} is not supported")
        if len(self.title.strip()) > 80:
            raise ValueError("visual title is too long")
        if len(self.items) > 8:
            raise ValueError("visual items should not exceed eight entries")
        if len(self.relationships) > 8:
            raise ValueError("visual relationships should not exceed eight entries")
        if len(self.columns) > 6:
            raise ValueError("visual columns should not exceed six entries")
        if len(self.rows) > 8:
            raise ValueError("visual rows should not exceed eight entries")
        if len(self.metrics) > 6:
            raise ValueError("visual metrics should not exceed six entries")
        if len(self.axes) > 2:
            raise ValueError("visual axes should not exceed two entries")
        for item in self.items:
            if not item.strip():
                raise ValueError("visual items cannot contain empty strings")
            if len(item.strip()) > 100:
                raise ValueError("visual item is too long")
        for relationship in self.relationships:
            if not relationship.strip():
                raise ValueError("visual relationships cannot contain empty strings")
            if len(relationship.strip()) > 120:
                raise ValueError("visual relationship is too long")
        for column in self.columns:
            if not column.strip():
                raise ValueError("visual columns cannot contain empty strings")
            if len(column.strip()) > 60:
                raise ValueError("visual column is too long")
        for row in self.rows:
            if not row:
                raise ValueError("visual rows cannot be empty")
            if len(row) > 6:
                raise ValueError("visual row should not exceed six cells")
            for cell in row:
                if not cell.strip():
                    raise ValueError("visual row cells cannot be empty")
                if len(cell.strip()) > 120:
                    raise ValueError("visual row cell is too long")
        for metric in self.metrics:
            for key, value in metric.items():
                if key not in {"value", "label", "context"}:
                    raise ValueError(f"visual metric field {key!r} is not supported")
                if len(str(value).strip()) > 100:
                    raise ValueError("visual metric field is too long")
        for axis in self.axes:
            if not axis.strip():
                raise ValueError("visual axes cannot contain empty strings")
            if len(axis.strip()) > 80:
                raise ValueError("visual axis is too long")
        if len(self.note.strip()) > 180:
            raise ValueError("visual note is too long")

    @classmethod
    def from_dict(cls, data: dict[str, Any] | None) -> "VisualSpec":
        if not data:
            return cls()
        items = [str(item).strip() for item in data.get("items", []) if str(item).strip()][:8]
        relationships = [
            str(item).strip()
            for item in data.get("relationships", [])
            if str(item).strip()
        ][:8]
        columns = [str(item).strip() for item in data.get("columns", []) if str(item).strip()][:6]
        rows = [
            [str(cell).strip() for cell in row if str(cell).strip()]
            for row in data.get("rows", [])
            if isinstance(row, list)
        ][:8]
        metrics = [
            {
                str(key): str(value).strip()
                for key, value in metric.items()
                if str(value).strip()
            }
            for metric in data.get("metrics", [])
            if isinstance(metric, dict)
        ][:6]
        axes = [str(item).strip() for item in data.get("axes", []) if str(item).strip()][:2]
        return cls(
            type=str(data.get("type", "none")),
            title=str(data.get("title", "")),
            items=items,
            relationships=relationships,
            columns=columns,
            rows=[row for row in rows if row],
            metrics=metrics,
            axes=axes,
            note=str(data.get("note", "")),
        )


@dataclass(frozen=True)
class Slide:
    slide_number: int
    title: str
    layout: str
    bullet_points: list[str]
    speaker_script: str
    detail_points: list[str] = field(default_factory=list)
    visual: VisualSpec = field(default_factory=VisualSpec)
    composition: CompositionSpec = field(default_factory=CompositionSpec)
    highlight_cues: list[HighlightCue] = field(default_factory=list)

    def validate(self) -> None:
        if self.slide_number < 1:
            raise ValueError("slide_number must be positive")
        if not self.title.strip():
            raise ValueError("slide title is required")
        if len(self.title.strip()) > 80:
            raise ValueError("slide title is too long for a presentation slide")
        if not self.bullet_points:
            raise ValueError("slide must contain at least one bullet point")
        if len(self.bullet_points) > 4:
            raise ValueError("slide must contain at most four bullet points")
        if self.detail_points and len(self.detail_points) != len(self.bullet_points):
            raise ValueError("detail_points must be empty or align one-to-one with bullet_points")
        for bullet in self.bullet_points:
            if not bullet.strip():
                raise ValueError("slide bullet points cannot be empty")
            if len(bullet.strip()) > 120:
                raise ValueError("slide bullet point is too long")
        for detail in self.detail_points:
            if not detail.strip():
                raise ValueError("detail_points cannot contain empty strings")
            if len(detail.strip()) > 160:
                raise ValueError("slide detail point is too long")
        if not self.speaker_script.strip():
            raise ValueError("speaker_script is required")
        if len(self.speaker_script.strip()) < 20:
            raise ValueError("speaker_script is too short")
        self.visual.validate()
        if self.visual.type == "comparison_table" and self.visual.rows and len(self.visual.rows) != len(self.bullet_points):
            raise ValueError("comparison_table visual rows must align one-to-one with bullet_points")
        if self.visual.type == "metric_cards":
            card_count = len(self.visual.metrics or self.visual.items)
            if card_count and card_count != len(self.bullet_points):
                raise ValueError("metric_cards visual cards must align one-to-one with bullet_points")
        self.composition.validate()
        valid_targets = {f"bullet_{index}" for index in range(1, len(self.bullet_points) + 1)}
        for cue in self.highlight_cues:
            cue.validate()
            if cue.target not in valid_targets:
                raise ValueError(f"highlight target {cue.target!r} does not match an existing bullet")

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Slide":
        bullet_points = [str(item) for item in data["bullet_points"] if str(item).strip()][:4]
        detail_points = [str(item).strip() for item in data.get("detail_points", []) if str(item).strip()]
        if len(detail_points) > len(bullet_points):
            detail_points = detail_points[: len(bullet_points)]
        elif len(detail_points) != len(bullet_points):
            detail_points = []
        if not any(detail_points):
            detail_points = []
        highlight_cues = [
            HighlightCue.from_dict(item)
            for item in data.get("highlight_cues", [])
            if str(item.get("target", "")).removeprefix("bullet_").isdigit()
            and int(str(item.get("target", "")).split("_", 1)[1]) <= len(bullet_points)
        ]
        return cls(
            slide_number=int(data["slide_number"]),
            title=str(data["title"]),
            layout=str(data.get("layout", "title_and_bullets")),
            bullet_points=bullet_points,
            speaker_script=str(data["speaker_script"]),
            detail_points=detail_points,
            visual=VisualSpec.from_dict(data.get("visual")),
            composition=CompositionSpec.from_dict(data.get("composition")),
            highlight_cues=highlight_cues,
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
        if not self.audience.strip():
            raise ValueError("audience is required")
        if not self.learning_objectives:
            raise ValueError("course plan must contain learning objectives")
        if not self.slides:
            raise ValueError("course plan must contain at least one slide")
        if len(self.slides) > 12:
            raise ValueError("course plan should not exceed 12 slides")
        expected = list(range(1, len(self.slides) + 1))
        actual = [slide.slide_number for slide in self.slides]
        if actual != expected:
            raise ValueError(f"slide numbers must be sequential: expected {expected}, got {actual}")
        titles = [slide.title.strip() for slide in self.slides]
        if len(set(titles)) != len(titles):
            raise ValueError("slide titles must be unique")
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
    slide_image_paths: list[Path]
    audio_paths: list[Path]
    subtitle_path: Path | None
    video_path: Path | None
    provider: str
    llm_provider: str = ""
    tts_provider: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "output_dir": str(self.output_dir),
            "course_plan_path": str(self.course_plan_path),
            "presentation_path": str(self.presentation_path) if self.presentation_path else None,
            "slide_image_paths": [str(path) for path in self.slide_image_paths],
            "audio_paths": [str(path) for path in self.audio_paths],
            "subtitle_path": str(self.subtitle_path) if self.subtitle_path else None,
            "video_path": str(self.video_path) if self.video_path else None,
            "provider": self.provider,
            "llm_provider": self.llm_provider or self.provider,
            "tts_provider": self.tts_provider or self.provider,
        }
