"""
GRANDCLASS PROMPTING BRIDGE
Converts narrative states to visual prompts for video generation.

Framework:
Narrative (PEP-v5 Synthesis)
  ↓ [Emotional State Extraction]
Emotional Frequencies (E3, D3, C3, etc.)
  ↓ [Symbolic Logic Mapping]
Geometric Forms (W-sit pose, wolf-ash, void, etc.)
  ↓ [Visual Element Generation]
Visual Prompts (hands, chaos, transformation, silhouette)
  ↓ [Scene Planning]
Video Generation Prompts
  ↓ [Output]
App Opening Video
"""

from dataclasses import dataclass
from typing import Dict, List, Tuple, Optional
from enum import Enum
import json


# ============================================================================
# EMOTIONAL STATES & FREQUENCIES
# ============================================================================

class EmotionalFrequency(Enum):
    """Musical frequencies mapped to emotional states."""
    # Chaos/Emergence (High frequency)
    E5 = ("E5", 659.25, "chaos", "emergence", "birth")
    D5 = ("D5", 587.33, "confusion", "transition", "becoming")
    C5 = ("C5", 523.25, "clarity", "awakening", "realization")
    
    # Transformation (Mid frequency)
    E4 = ("E4", 329.63, "descent", "introspection", "inversion")
    D4 = ("D4", 293.66, "conflict", "struggle", "pressure")
    C4 = ("C4", 261.63, "resolution", "balance", "harmony")
    
    # Resolution (Low frequency)
    E3 = ("E3", 164.81, "void", "peace", "silence")
    D3 = ("D3", 146.83, "stillness", "acceptance", "surrender")
    C3 = ("C3", 130.81, "foundation", "grounding", "completion")


# ============================================================================
# SYMBOLIC FORMS
# ============================================================================

class SymbolicForm(Enum):
    """Geometric/symbolic forms for visual representation."""
    # Poses
    W_SIT = ("W-sit", "calculated peace", "control", "rigidity")
    FETAL = ("fetal", "vulnerability", "protection", "retreat")
    OPEN_PALM = ("open palm", "acceptance", "offering", "surrender")
    CLENCHED_FIST = ("clenched fist", "resistance", "power", "struggle")
    
    # Transformations
    WOLF_ASH = ("wolf-ash", "wrath neutralized", "transformation", "release")
    DUST_EXPLOSION = ("dust explosion", "internal storm", "cathartic release", "dispersal")
    VOID = ("void", "emptiness", "peace", "non-being")
    
    # Elements
    HANDS_EMERGING = ("hands emerging", "agency", "creation", "emergence")
    TANGLED_LINES = ("tangled lines", "chaos", "confusion", "complexity")
    FLOWING_HAIR = ("flowing hair", "freedom", "movement", "release")
    SILHOUETTE = ("silhouette", "identity", "presence", "completion")


# ============================================================================
# VISUAL ELEMENTS
# ============================================================================

@dataclass
class VisualElement:
    """A single visual element in the scene."""
    name: str
    description: str
    color: str
    opacity: float  # 0.0-1.0
    scale: float    # 0.0-1.0
    animation: str  # "fade_in", "emerge", "transform", "dissolve", etc.
    duration: float # seconds
    timing: str     # "start", "overlap", "sequence"


# ============================================================================
# SCENE PLANNING
# ============================================================================

@dataclass
class Scene:
    """A single scene in the video sequence."""
    id: int
    name: str
    duration: float  # seconds
    background_color: str
    elements: List[VisualElement]
    emotional_state: str
    narrative_beat: str


@dataclass
class VideoSequence:
    """Complete video sequence."""
    title: str
    total_duration: float
    scenes: List[Scene]
    music_track: str
    frame_rate: int


# ============================================================================
# NARRATIVE ANALYZER
# ============================================================================

class NarrativeAnalyzer:
    """Extracts emotional states and symbolic logic from narrative."""

    def __init__(self, narrative: str):
        self.narrative = narrative
        self.sentences = narrative.split(".")
        self.emotional_arc = []
        self.symbolic_sequence = []

    def analyze(self) -> Tuple[List[str], List[str]]:
        """
        Extract emotional arc and symbolic sequence from narrative.
        
        Returns:
            (emotional_states, symbolic_forms)
        """
        # Phase 1: Emotional State Detection
        for i, sentence in enumerate(self.sentences):
            emotion = self._detect_emotion(sentence)
            if emotion:
                self.emotional_arc.append(emotion)

        # Phase 2: Symbolic Form Detection
        for sentence in self.sentences:
            symbol = self._detect_symbol(sentence)
            if symbol:
                self.symbolic_sequence.append(symbol)

        return self.emotional_arc, self.symbolic_sequence

    def _detect_emotion(self, sentence: str) -> Optional[str]:
        """Detect emotional state from sentence."""
        keywords = {
            "chaos": ["chaos", "confusion", "scattered", "broken", "shattered"],
            "emergence": ["emerge", "birth", "begin", "start", "appear"],
            "descent": ["descend", "fall", "sink", "down", "deep"],
            "conflict": ["conflict", "struggle", "fight", "against", "resist"],
            "resolution": ["resolve", "solve", "fix", "heal", "complete"],
            "void": ["void", "empty", "silence", "peace", "still"],
            "transformation": ["transform", "change", "become", "shift", "evolve"],
        }

        sentence_lower = sentence.lower()
        for emotion, keywords_list in keywords.items():
            if any(kw in sentence_lower for kw in keywords_list):
                return emotion

        return None

    def _detect_symbol(self, sentence: str) -> Optional[str]:
        """Detect symbolic form from sentence."""
        keywords = {
            "hands": ["hand", "hands", "palm", "finger", "grasp"],
            "wolf": ["wolf", "beast", "animal", "creature", "wrath"],
            "void": ["void", "empty", "nothing", "absence", "null"],
            "silhouette": ["silhouette", "shadow", "outline", "figure", "form"],
            "dust": ["dust", "ash", "particle", "disperse", "scatter"],
            "hair": ["hair", "flow", "wave", "stream", "movement"],
        }

        sentence_lower = sentence.lower()
        for symbol, keywords_list in keywords.items():
            if any(kw in sentence_lower for kw in keywords_list):
                return symbol

        return None


# ============================================================================
# VISUAL PROMPT GENERATOR
# ============================================================================

class VisualPromptGenerator:
    """Converts emotional states and symbols to visual prompts."""

    EMOTIONAL_TO_COLOR = {
        "chaos": "#FF6B6B",           # Red
        "emergence": "#FFE66D",       # Yellow
        "descent": "#4A5568",         # Dark gray
        "conflict": "#C92A2A",        # Dark red
        "resolution": "#51CF66",      # Green
        "void": "#1A1A1A",            # Black
        "transformation": "#9775FA",  # Purple
    }

    EMOTIONAL_TO_FREQUENCY = {
        "chaos": EmotionalFrequency.E5,
        "emergence": EmotionalFrequency.D5,
        "descent": EmotionalFrequency.E4,
        "conflict": EmotionalFrequency.D4,
        "resolution": EmotionalFrequency.C4,
        "void": EmotionalFrequency.E3,
        "transformation": EmotionalFrequency.D3,
    }

    def __init__(self, emotional_arc: List[str], symbolic_sequence: List[str]):
        self.emotional_arc = emotional_arc
        self.symbolic_sequence = symbolic_sequence
        self.scenes = []

    def generate_scenes(self) -> List[Scene]:
        """Generate scenes from emotional arc and symbols."""
        # Group emotions and symbols into scenes
        for i, emotion in enumerate(self.emotional_arc):
            symbol = self.symbolic_sequence[i] if i < len(self.symbolic_sequence) else "silhouette"
            
            scene = self._create_scene(i, emotion, symbol)
            self.scenes.append(scene)

        return self.scenes

    def _create_scene(self, scene_id: int, emotion: str, symbol: str) -> Scene:
        """Create a single scene."""
        color = self.EMOTIONAL_TO_COLOR.get(emotion, "#FFFFFF")
        frequency = self.EMOTIONAL_TO_FREQUENCY.get(emotion, EmotionalFrequency.C4)

        elements = self._generate_elements(emotion, symbol, color)

        return Scene(
            id=scene_id,
            name=f"{emotion.capitalize()} - {symbol.capitalize()}",
            duration=3.0,  # 3 seconds per scene
            background_color=color,
            elements=elements,
            emotional_state=emotion,
            narrative_beat=symbol,
        )

    def _generate_elements(self, emotion: str, symbol: str, color: str) -> List[VisualElement]:
        """Generate visual elements for a scene."""
        elements = []

        # Base element (symbol)
        elements.append(VisualElement(
            name=symbol,
            description=f"Visual representation of {symbol}",
            color=color,
            opacity=0.9,
            scale=0.8,
            animation="emerge",
            duration=1.5,
            timing="start",
        ))

        # Supporting elements
        if emotion == "chaos":
            elements.append(VisualElement(
                name="tangled_lines",
                description="Chaotic, tangled lines",
                color="#FF9999",
                opacity=0.6,
                scale=1.0,
                animation="fade_in",
                duration=1.0,
                timing="overlap",
            ))

        elif emotion == "descent":
            elements.append(VisualElement(
                name="falling_particles",
                description="Particles falling downward",
                color="#999999",
                opacity=0.5,
                scale=0.5,
                animation="fall",
                duration=2.0,
                timing="sequence",
            ))

        elif emotion == "void":
            elements.append(VisualElement(
                name="silence",
                description="Complete silence and stillness",
                color="#000000",
                opacity=1.0,
                scale=1.0,
                animation="hold",
                duration=2.0,
                timing="start",
            ))

        return elements

    def generate_prompt(self) -> str:
        """Generate a single comprehensive video prompt."""
        prompt_parts = []

        # Opening
        prompt_parts.append("Create a 45-second artistic video sequence:")
        prompt_parts.append("")

        # Scene descriptions
        for i, scene in enumerate(self.scenes):
            prompt_parts.append(f"Scene {i+1} ({scene.duration}s): {scene.name}")
            prompt_parts.append(f"  Background: {scene.background_color}")
            prompt_parts.append(f"  Emotional tone: {scene.emotional_state}")
            
            for element in scene.elements:
                prompt_parts.append(f"  - {element.name}: {element.description}")
                prompt_parts.append(f"    Animation: {element.animation} ({element.duration}s)")
            prompt_parts.append("")

        # Style guidance
        prompt_parts.append("Style: Artistic, abstract, minimalist")
        prompt_parts.append("Transitions: Smooth, flowing, organic")
        prompt_parts.append("Music: Ambient, emotional, evolving")

        return "\n".join(prompt_parts)


# ============================================================================
# GRANDCLASS PROMPTING ORCHESTRATOR
# ============================================================================

class GrandclassPromptingBridge:
    """Main orchestrator for the entire bridge."""

    def __init__(self, narrative: str):
        self.narrative = narrative
        self.analyzer = NarrativeAnalyzer(narrative)
        self.generator = None
        self.video_prompt = None

    def build_prompt(self) -> str:
        """
        Complete pipeline:
        Narrative → Emotions → Symbols → Scenes → Video Prompt
        """
        # Step 1: Analyze narrative
        emotional_arc, symbolic_sequence = self.analyzer.analyze()

        # Step 2: Generate scenes
        self.generator = VisualPromptGenerator(emotional_arc, symbolic_sequence)
        scenes = self.generator.generate_scenes()

        # Step 3: Generate video prompt
        self.video_prompt = self.generator.generate_prompt()

        return self.video_prompt

    def get_video_sequence(self) -> VideoSequence:
        """Get structured video sequence."""
        if not self.generator:
            self.build_prompt()

        return VideoSequence(
            title="App Opening Sequence",
            total_duration=45.0,
            scenes=self.generator.scenes,
            music_track="ambient_emotional",
            frame_rate=30,
        )

    def export_json(self) -> str:
        """Export video sequence as JSON."""
        sequence = self.get_video_sequence()

        data = {
            "title": sequence.title,
            "total_duration": sequence.total_duration,
            "frame_rate": sequence.frame_rate,
            "music_track": sequence.music_track,
            "scenes": [
                {
                    "id": scene.id,
                    "name": scene.name,
                    "duration": scene.duration,
                    "background_color": scene.background_color,
                    "emotional_state": scene.emotional_state,
                    "narrative_beat": scene.narrative_beat,
                    "elements": [
                        {
                            "name": elem.name,
                            "description": elem.description,
                            "color": elem.color,
                            "opacity": elem.opacity,
                            "scale": elem.scale,
                            "animation": elem.animation,
                            "duration": elem.duration,
                            "timing": elem.timing,
                        }
                        for elem in scene.elements
                    ],
                }
                for scene in sequence.scenes
            ],
        }

        return json.dumps(data, indent=2)


# ============================================================================
# SELF-TEST
# ============================================================================

def self_test() -> bool:
    """Run tests on Grandclass Prompting Bridge."""
    results = []

    # Test narrative
    test_narrative = """
    The system emerges from chaos. Hands begin to form from tangled lines.
    The descent begins as darkness falls. Conflict rages within.
    The wolf transforms to ash. Particles dissolve into void.
    Finally, silence. A silhouette remains, peaceful and complete.
    """

    # Test 1: Analyzer runs
    analyzer = NarrativeAnalyzer(test_narrative)
    emotions, symbols = analyzer.analyze()
    results.append(("Analyzer extracts emotions", len(emotions) > 0))
    results.append(("Analyzer extracts symbols", len(symbols) > 0))

    # Test 2: Generator creates scenes
    generator = VisualPromptGenerator(emotions, symbols)
    scenes = generator.generate_scenes()
    results.append(("Generator creates scenes", len(scenes) > 0))

    # Test 3: Scenes have elements
    results.append(("Scenes have elements", all(len(s.elements) > 0 for s in scenes)))

    # Test 4: Bridge generates prompt
    bridge = GrandclassPromptingBridge(test_narrative)
    prompt = bridge.build_prompt()
    results.append(("Bridge generates prompt", len(prompt) > 100))

    # Test 5: JSON export works
    json_export = bridge.export_json()
    results.append(("JSON export works", len(json_export) > 100))

    # Test 6: Video sequence created
    sequence = bridge.get_video_sequence()
    results.append(("Video sequence created", sequence.total_duration > 0))

    # Print results
    passed = sum(1 for r in results if r[1] == True)
    failed = sum(1 for r in results if r[1] != True)
    for desc, ok, *rest in results:
        status = "PASS" if ok else "FAIL"
        detail = f" — {rest[0]}" if rest else ""
        print(f"  [{status}] {desc}{detail}")
    print(f"\n{passed} passed, {failed} failed")
    return failed == 0


# ============================================================================
# MAIN
# ============================================================================

if __name__ == "__main__":
    print("GRANDCLASS PROMPTING BRIDGE")
    print("Narrative → Visual Prompts → Video Generation\n")

    # Test narrative
    test_narrative = """
    The system emerges from chaos. Hands begin to form from tangled lines.
    The descent begins as darkness falls. Conflict rages within.
    The wolf transforms to ash. Particles dissolve into void.
    Finally, silence. A silhouette remains, peaceful and complete.
    """

    # Build prompt
    print("Building visual prompt from narrative...\n")
    bridge = GrandclassPromptingBridge(test_narrative)
    prompt = bridge.build_prompt()

    print("=== VIDEO PROMPT ===")
    print(prompt)
    print()

    # Export JSON
    print("=== VIDEO SEQUENCE (JSON) ===")
    json_export = bridge.export_json()
    print(json_export[:500] + "...\n")

    # Run self-test
    print()
    all_pass = self_test()
    exit(0 if all_pass else 1)
