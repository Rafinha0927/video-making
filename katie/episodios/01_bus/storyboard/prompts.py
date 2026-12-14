"""Prompts del storyboard V4 (una imagen por plano) para ElevenLabs, modelo gpt-image-2.5-sunburst, 9:16.
Escribe prompts.json. Los planos de la escena 1 ya existen en Blender; E2-P2, E3-P2 y E7-P2 son las pruebas.
"""
import json, os

ESTILO = ("Use the reference image ONLY for character design and art style (the same blocky toy KATIE and the same "
          "BUS DRIVER, same light-blue bus interior); do not copy its composition. Vertical 9:16 frame, 3D toy-like "
          "blocky render: soft beveled plastic blocks with rounded cube edges, matte clay-like materials, Blender "
          "Cycles look, saturated but soft colors, soft daylight. Characters have square beveled heads with FLAT 2D "
          "cartoon faces printed on the cube (black oval eyes with white highlights, simple brows and mouth). "
          "Original designs, no real brands or logos. Keep the bottom 18% and the right 14% of the frame free of "
          "faces and hands. On-screen text only where stated, in Spanish, spelled exactly.")
KATIE = ("KATIE: young woman, dark brown blocky hair in a high ponytail, cream top with an amber #F5A400 waistband, "
         "blue bag strap across the chest, usually holding a takeaway coffee cup. Only Katie wears amber.")
CONDUCTOR = "BUS DRIVER: dark sunglasses, navy blue uniform, big easy smile, hands on a dark blue steering wheel."
SUPERVISOR = ("SUPERVISOR: formal passenger in a grey suit with thin glasses, clipboard and pen, a name badge that "
              "reads \"SUPERVISOR\", serious and distant expression.")
HIJO = "SON: small blocky schoolboy with a red school backpack, totally calm."
BUS = ("Setting: light-blue city bus interior, warm side light through the windows, a sleeping passenger and a "
       "passenger reading a newspaper in the background. Phone A on a hands-free mount on the dashboard; phone B "
       "fixed on the dashboard edge with a tiny red LED.")

P = {
 "E2-P1": ("KC", "Medium side shot, 35 mm. Katie steps up into the bus through the front door and raises one hand in a greeting, coffee cup firm in the other hand, tired smile. Daylight floods in through the open door. The driver sits at the wheel at the frame edge."),
 "E2-P3": ("B", "Detail of phone A on its hands-free dashboard mount, 85 mm, screen readable: an incoming-call interface with a simple heart avatar icon and the caller name \"Esposa\". No brand, no face."),
 "E2-P4": ("K", "Close-up of Katie, 70 mm. Her smile has just dropped, eyebrows raised in surprise; she glances from the driver to the phone on the dashboard."),
 "E2-P5": ("KS H", "Medium shot of a bus seat, 35 mm. Katie sits down and exhales, coffee in hand. In the soft-focus background the supervisor writes on his clipboard and the schoolboy with the red backpack sits further back."),
 "E2-P6": ("KC", "Wide interior shot, 24 mm, slight motion blur. The bus lurches forward: Katie is thrown back against her seat, coffee still in hand, mouth open in a startled scream. The newspaper reader does not react."),
 "E3-P1": ("K", "Medium shot of Katie by the bus window, 50 mm. Relieved smile, she points outside at a small office building with a big easy-to-read sign \"OFICINA\" on a sunny street."),
 "E3-P3": ("C", "Detail, 85 mm: the driver's blocky hand turns the volume knob of the bus radio up, as the wrong answer to the stop request. Small musical notes graphic is not needed; keep it a clean product-style detail."),
 "E3-P4": ("K", "Exterior side shot, 35 mm, moderate motion blur: the light-blue city bus drives past the \"OFICINA\" building without slowing down; Katie is visible behind the bus window looking back at it."),
 "E3-P5": ("K", "Close-up of Katie, 70 mm. Her smile turns into disbelief; she turns her head toward the stop button on the pole."),
 "E4-P1": ("K", "Detail from a diagonal angle, 85 mm: Katie's blocky finger hammers the yellow \"STOP\" button on a light-blue pole, three motion-smeared presses, small red indicator light on."),
 "E4-P2": ("C", "Detail, 50 mm: the driver, unbothered, presses a dashboard switch with a window icon that opens all the bus windows."),
 "E4-P3": ("KS", "Wide interior shot, 28 mm, daylight: all the windows slide open and a strong gust blows through; Katie's ponytail and a newspaper flap sideways; the sleeping passenger stays perfectly still; the supervisor keeps writing."),
 "E4-P4": ("K", "Close-up of Katie, 70 mm: eyes squinting against the wind, ponytail blown sideways, gripping the seat, glaring with silent protest."),
 "E5-P1": ("KC", "Medium shot down the aisle, 35 mm: Katie gets up, walks toward the driver with her coffee and points firmly at the front door."),
 "E5-P2": ("K", "Close-up of Katie, 70 mm: frowning hard, pointing insistently off-frame toward the door, lips pressed together (a frustrated \"Mmm!\")."),
 "E5-P3": ("C", "Detail, 85 mm, side light: the driver's hand pulls out a small pack of chewing gum without looking at Katie. Generic gum pack, no brand."),
 "E5-P4": ("KC", "Medium two-shot, 50 mm: the driver holds out a stick of gum toward Katie with a friendly smile; Katie stands rigid and incredulous next to him."),
 "E5-P5": ("KS", "Detail, 85 mm, focus shift: Katie's hand lowers in the foreground and behind it a formal passenger's name badge reading \"SUPERVISOR\" comes into focus."),
 "E6-P1": ("KS", "Medium shot of the supervisor at eye level, 50 mm: he lifts his clipboard, badge \"SUPERVISOR\" clearly visible. Katie leans in from the side, hopeful that he will listen."),
 "E6-P2": ("K", "Medium shot of Katie, 35 mm: pleading face, pointing urgently toward the driver and the door at the same time."),
 "E6-P3": ("S", "Detail of the supervisor's clipboard, 85 mm, large text: a checklist where the box \"PUNTUALIDAD\" gets a big green check mark from his pen."),
 "E6-P4": ("S", "Close-up of the supervisor, 70 mm, soft neutral light: he nods with satisfaction as if everything is perfectly fine."),
 "E6-P5": ("K", "Close-up of Katie, 70 mm: frozen, her eyes slide from the supervisor to the driver in quiet disbelief."),
 "E6-P6": ("", "Exterior front-oblique shot, 28 mm, motion blur: the light-blue bus runs straight through a red traffic light on a sunny street without slowing down."),
 "E7-P1": ("KC", "Medium shot, 50 mm: Katie leans toward the driver again and discovers phone B on the dashboard; she sees her own face on its screen. Tiny red LED glowing."),
 "E7-P3": ("", "Detail of the phone B screen filling more than 60% of the frame: fictional livestream app with a red \"EN VIVO\" badge and two big comment bubbles reading \"Qué paciencia\" and \"Denle un aumento\" with heart emojis."),
 "E7-P4": ("K", "Close-up of Katie, 70 mm: wide eyes, pointing at herself, staring straight into the phone camera (a shocked \"Eeeh!?\")."),
 "E7-P5": ("C", "Medium shot of the driver, 50 mm: grinning toward phone B on the dashboard while still driving, the phone screen visible at the side of the frame."),
 "E7-P6": ("H", "Detail, 85 mm: phone A on the dashboard shows an incoming call with a red backpack icon and the name \"Campeón\"; in the soft background the schoolboy at the back of the bus holds his own phone to his ear."),
 "E8-P1": ("H", "Medium shot, 50 mm: the schoolboy with the red backpack sits on the back seat of the same bus, calmly calling on his phone. Clearly inside the bus."),
 "E8-P2": ("C", "Close-up of the driver, 55 mm: big proud smile, answering the call on the hands-free phone."),
 "E8-P3": ("K", "Low detail shot, 85 mm: the driver's blocky shoe stomps the accelerator pedal; in the background Katie clings to a seat back."),
 "E8-P4": ("", "Exterior side shot, 28 mm, fast pan blur: the bus scrapes a parked blocky car and knocks its side mirror off, cartoon style, no people hurt, and keeps going."),
 "E8-P5": ("K", "Medium interior shot, 35 mm: Katie looks out through the windshield, horrified, gripping a pole with both hands; ahead, a simple school building facade fills the windshield (a terrified scream)."),
 "E8-P6": ("", "Wide shot, 24 mm, cartoon impact: the bus front breaks through a classroom wall made of light blocky panels and stops; stylized bricks and a puff of dust fall away; a teacher and 3–4 blocky students stand safely to the side, nobody hurt, no blood."),
 "E8-P7": ("S", "Medium shot, 50 mm: inside the dusty classroom-bus scene, the supervisor calmly ticks a box on his clipboard while the dust settles; the students behind him look calm."),
 "E9-P1": ("CH", "Medium shot of the front door, 35 mm: the bus door is already wide open and the schoolboy with the red backpack hops off into the classroom; the driver waves goodbye."),
 "E9-P2": ("K", "Close-up of Katie, 50 mm: she looks at the open door, then at the driver, and carefully sets her coffee cup down on a seat."),
 "E9-P3": ("KC", "Medium shot, 35 mm: Katie stands stiffly in front of the driver and raises one arm to make a formal complaint."),
 "E9-P4": ("K", "Close-up of Katie, 70 mm: she explodes in a furious shout, slanted angry brows, tense blocky arms, a small black censor bar over her mouth."),
 "E9-P5": ("", "Detail of the phone B screen, 85 mm: the livestream viewer counter jumps to \"98.000\", hearts and laughing reactions, one big comment reading \"Pasajera loca\"."),
 "E9-P6": ("CS", "Medium shot of the driver, 50 mm, mirrored composition of the earlier gum offer: he holds out the same pack of gum; the supervisor writes in the background."),
 "E10-P1": ("K", "Detail of Katie's phone, 85 mm: a viral social clip of her angry shout with a headline overlay \"PASAJERA AGRESIVA\" and lots of reactions. Fictional app."),
 "E10-P2": ("", "A TV news frame filling the whole image: a fictional blocky news anchor in a suit at a desk with a flat graphic background and a red banner \"ÚLTIMA HORA\". No real channel logos."),
 "E10-P3": ("K", "Detail: a looping viral clip frame of Katie's censored shout, cropped tight, with emoji stickers and laughing reactions around it."),
 "E10-P4": ("CS", "Medium shot, 50 mm, soft institutional light, clean neutral wall with a fictional transit company logo: the supervisor hangs a medal on the smiling driver."),
 "E10-P5": ("C", "Medium shot of the driver, 50 mm: holding a trophy and wearing the medal, proud; behind him a framed sign \"EMPLEADO DEL MES\"."),
 "E10-P6": ("S", "Close-up of the supervisor, 70 mm: clapping proudly, clipboard with all boxes checked tucked under his arm."),
 "E10-P7": ("K", "Close-up of Katie on the sidewalk next to the school, 70 mm: holding her coffee and her phone, face of incredulous rage, no tears."),
 "E10-P8": ("C", "Detail: a phone screen filling the whole frame shows the news freeze-frame of the driver at the wheel of the bus."),
 "E11-P1": ("C", "View from behind the driver's seat toward the steering wheel and the sunny street ahead through the windshield, the same calm morning as the very first shot of the episode. No medal visible."),
}

GRUPOS = {"K": KATIE, "C": CONDUCTOR, "S": SUPERVISOR, "H": HIJO}

def prompt(pid):
    quien, texto = P[pid]
    partes = [ESTILO] + [GRUPOS[c] for c in quien if c in GRUPOS] + [BUS, f"SHOT {pid}: {texto}"]
    return "\n\n".join(partes)

if __name__ == "__main__":
    out = {pid: prompt(pid) for pid in P}
    json.dump(out, open(os.path.join(os.path.dirname(__file__), "prompts.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(out), "prompts")
