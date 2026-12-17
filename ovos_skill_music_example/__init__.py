# Music – made with Emkay Blocks (https://blocks.emkay.ai).
# The blocks are in blocks.json in the repository; open it in Emkay Blocks to change them.
from ovos_workshop.decorators import intent_handler
from ovos_workshop.skills import OVOSSkill


def _face_expression(skill, name, seconds):
    """An expression on Emkay's face for a moment – happy, laughing, a wink … (ovos.face.expression). Inside *Emkay does these expressions* it is one of the steps."""
    from ovos_bus_client.message import Message
    step = {"name": name, "seconds": max(0.3, min(30.0, float(seconds or 2)))}
    building = getattr(skill, "_face_steps_building", None)
    if building is not None:
        building.append(step)
    else:
        skill.bus.emit(Message("ovos.face.expression", step))


def _note(skill, note, seconds, instrument):
    """Play a note (60 is middle C) on an instrument, and wait while it sounds – on Emkay's synth (ovos-phal-plugin-midi)."""
    import time
    from ovos_bus_client.message import Message
    seconds = max(0.05, float(seconds or 0.5))
    skill.bus.emit(Message("ovos.midi.events", {"source": skill.skill_id, "at": time.time() + 0.25, "events": [
        ["program", 0, 0, int(instrument)], ["note", 0, 0, int(note), 90, seconds * 0.9]]}))
    time.sleep(seconds)


def _drum(skill, drum):
    """Hit a drum, then wait a beat (a quarter of a second) – on Emkay's synth (ovos-phal-plugin-midi)."""
    import time
    from ovos_bus_client.message import Message
    skill.bus.emit(Message("ovos.midi.events", {"source": skill.skill_id, "at": time.time() + 0.25,
                                                "events": [["note", 0, 9, int(drum), 110, 0.2]]}))
    time.sleep(0.25)


def _jam(skill, jam):
    """The jam band (ovos-skill-jamband) plays a jam by its name – the nearest one – or one at random."""
    import random
    from difflib import SequenceMatcher
    from ovos_bus_client.message import Message
    listed = skill.bus.wait_for_response(Message("ovos.jamband.jams.list"), "ovos.jamband.jams.list.response", timeout=5)
    jams = (listed.data.get("jams") or []) if listed else []
    if not jams:
        skill.log.warning("the jam band didn't answer – is ovos-skill-jamband installed?")
        return
    alike = lambda j: SequenceMatcher(None, str(jam).lower(), str(j.get("name", "")).lower()).ratio()
    pick = max(jams, key=alike) if str(jam).strip() else random.choice(jams)
    skill.bus.emit(Message("ovos.jamband.jams.play", {"id": pick["id"]}))


def _stop_music(skill):
    """Stop the music: the jam band, a song, the synth's notes."""
    from ovos_bus_client.message import Message
    skill.bus.emit(Message("ovos.jamband.stop"))
    skill.bus.emit(Message("ovos.midi.stop"))


def _sound(skill, sound):
    """Play a sound from the little library, and wait while it sounds – on Emkay's synth (ovos-phal-plugin-midi)."""
    import time
    from ovos_bus_client.message import Message
    # (instrument, [(seconds after the start, note, length)])
    sounds = {
        "ding": (14, [(0, 84, 0.8)]),                                                  # tubular bell
        "fanfare": (56, [(0, 67, 0.15), (0.15, 72, 0.15), (0.3, 76, 0.15), (0.45, 79, 0.6)]),   # trumpet
        "oops": (57, [(0, 60, 0.25), (0.25, 56, 0.5)]),                                # trombone
        "level_up": (80, [(0, 72, 0.1), (0.1, 76, 0.1), (0.2, 79, 0.1), (0.3, 84, 0.3)]),     # square lead
        "magic": (8, [(0, 84, 0.1), (0.08, 88, 0.1), (0.16, 91, 0.1), (0.24, 96, 0.4)]),      # celesta
        "doorbell": (14, [(0, 76, 0.5), (0.5, 72, 0.8)]),
    }
    program, notes = sounds.get(sound, sounds["ding"])
    events = [["program", 0, 1, program]] + [["note", at, 1, note, 100, length] for at, note, length in notes]
    skill.bus.emit(Message("ovos.midi.events", {"source": skill.skill_id, "at": time.time() + 0.25, "events": events}))
    time.sleep(max(at + length for at, _, length in notes))


class MusicSkill(OVOSSkill):
    @intent_handler("hum_a_tune.intent")
    def handle_hum_a_tune(self, message):
        self.speak_dialog("say_1")
        _face_expression(self, "singing", 8)
        _note(self, 60, 0.4, 10)
        _note(self, 60, 0.4, 10)
        _note(self, 67, 0.4, 10)
        _note(self, 67, 0.4, 10)
        _note(self, 69, 0.4, 10)
        _note(self, 69, 0.4, 10)
        _note(self, 67, 0.8, 10)
        _note(self, 65, 0.4, 10)
        _note(self, 65, 0.4, 10)
        _note(self, 64, 0.4, 10)
        _note(self, 64, 0.4, 10)
        _note(self, 62, 0.4, 10)
        _note(self, 62, 0.4, 10)
        _note(self, 60, 0.8, 10)

    @intent_handler("drum_beat.intent")
    def handle_drum_beat(self, message):
        self.speak_dialog("say_2")
        for count in range(4):
            _drum(self, 36)
            _drum(self, 42)
            _drum(self, 38)
            _drum(self, 42)

    @intent_handler("let_s_have_a_party.intent")
    def handle_let_s_have_a_party(self, message):
        self.speak_dialog("say_3")
        _face_expression(self, "happy", 3)
        _jam(self, "")

    @intent_handler("the_party_is_over.intent")
    def handle_the_party_is_over(self, message):
        _stop_music(self)
        _face_expression(self, "tired", 3)
        self.speak_dialog("say_4")

    @intent_handler("cheer_for_me.intent")
    def handle_cheer_for_me(self, message):
        _sound(self, "fanfare")
        _face_expression(self, "laughing", 3)
        self.speak_dialog("say_5")
