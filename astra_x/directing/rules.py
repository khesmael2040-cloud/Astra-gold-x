"""24 versioned directing rules; contextual applicability is enforced by engine.py."""
RULE_ROWS = [
("CAM-01","CAMERA","Motivated camera movement","Every camera move has a narrative, emotional, spatial, or attention motive.","camera.movement","MAJOR"),
("CAM-02","CAMERA","Screen-axis continuity","Preserve screen direction/180-degree axis unless a deliberate legible crossing is designed.","camera.axis","MAJOR"),
("CAM-03","CAMERA","Foreground depth cue","Foreground adds motivated depth, scale, occlusion, or reveal; never decoration.","composition.foreground","MINOR"),
("CAM-04","CAMERA","Operator character","Camera behavior has coherent operating character; avoid sterile movement unless intentional.","camera.behavior","MINOR"),
("FRM-01","FRAME","Focus hierarchy","Define primary focus; depth of field never obscures essential medical/narrative detail.","composition.focus","MAJOR"),
("FRM-02","FRAME","Scale as emotion","Shot size/subject scale expresses power, intimacy, vulnerability, or spatial understanding.","composition.scale_intent","MINOR"),
("FRM-03","FRAME","Single attention leader","Each beat has one dominant moving/changing attention leader; secondary motion stays subordinate.","attention.primary_leader","MAJOR"),
("FRM-04","FRAME","Cut-point composition","Track key visual position, direction, and scale across connected shots/transitions.","continuity.cut_anchor","MAJOR"),
("LGT-01","LIGHT","Motivated source","Specify plausible light source, direction, quality, and role.","lighting.key_source","MAJOR"),
("LGT-02","LIGHT","Event-driven light change","Light changes only for a motivated event, reveal, environment, or emotional beat.","lighting.change_motivation","MINOR"),
("LGT-03","LIGHT","Informative shadows","Shadows support depth, shape, tension, or concealment without hiding required detail.","lighting.shadow_intent","MINOR"),
("LGT-04","LIGHT","Lighting continuity","Maintain source direction, color-temperature logic, and exposure across connected coverage.","continuity.lighting_signature","MAJOR"),
("PER-01","PERFORMANCE","Natural blink","Visible human faces use natural, non-looping blink behavior; no forced blink off-face.","performance.blink_behavior","MINOR"),
("PER-02","PERFORMANCE","Breath before speech","Where timing allows, include a natural preparatory breath without altering locked dialogue.","performance.speech_timing","MINOR"),
("PER-03","PERFORMANCE","Physical task","Give performer a motivated physical task/grounded gesture rather than idle generic motion.","performance.physical_task","MAJOR"),
("PER-04","PERFORMANCE","Performance specificity","Specify restrained character-consistent movement; prevent generic gestures and identity drift.","performance.specificity","MAJOR"),
("EDT-01","EDIT","Enter before event","Where useful, establish anticipation/spatial context before key action.","editing.pre_event_handle_sec","MINOR"),
("EDT-02","EDIT","Hold after line","Preserve post-line reaction/visual hold when it adds comprehension or emotional weight.","editing.post_line_handle_sec","MINOR"),
("EDT-03","EDIT","Sound leads picture","J-cuts/pre-laps only when incoming sound meaningfully prepares next visual beat.","editing.sound_transition","MINOR"),
("EDT-04","EDIT","Motivated transition","Transition is motivated by action, shape, sound, camera direction, or narrative progression.","editing.transition_motivation","MAJOR"),
("WRL-01","WORLD","Controlled imperfection","Material imperfections add credibility but never compromise clinical cleanliness/accuracy.","world.imperfection_policy","MAJOR"),
("WRL-02","WORLD","Material history","Clothing/props maintain coherent material, fit, wear, and state.","world.wardrobe_prop_state","MINOR"),
("WRL-03","WORLD","Background life","Background motion obeys world physics and remains subordinate to attention leader.","world.background_motion","MINOR"),
("WRL-04","WORLD","Spatial persistence","Environment/object placement persists across angles unless motivated change is recorded.","continuity.world_signature","MAJOR"),
]
RULES=[{"id":r[0],"group":r[1],"name":r[2],"principle":r[3],"evidence_path":r[4],"severity":r[5]} for r in RULE_ROWS]
RULES_BY_ID={r["id"]:r for r in RULES}
assert len(RULES)==24 and len(RULES_BY_ID)==24
