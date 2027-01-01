# Look D: THE SUBWAY MAP

`1-the-map.png`, `2-the-file.png`, `3-the-check.png`, each from the `.html` of the same name; all the paint is in `subway.css`.
These show how the parts look. They are not screens: the camera decides what is in frame.

- **Wall:** very large, near-black glazed tiles (`#171F26` to `#0C1115`, joints `#05080A`), plain until a lit tube is near: then its light breaks at the joints and the tile edges glint.
- **Material:** glass (tubes, lenses, lamps) and enamel (rings, signs, the file, the robot), held by steel screws, clamps and caps.
- **Colours:** hero route yellow `#FFC61A` · agent sky blue `#63CFFF` on white enamel · good green `#35E884` · bad red `#FF3F38` · quiet lines cobalt `#223EA2`, violet `#4A2A98`, smoke glass `#48545F` · signs `#17202A` with letters `#F4F1E6` · the file cream `#EFEBDD` with ink `#12181D`.
- **Shapes:** PLACE = a white enamel ring, its name on a separate dark sign below it (never across the ring, which would copy a real city) · ACTOR = the robot, in its one-car train or on foot on the tube · ROUTE = a glass tube with 45 and 90 degree bends, in 3 states: lit, calm, quiet · MARK = a signal lamp with its word in lit dots, wired to its stop · FILE = a cream panel whose 4 headings are 4 stops on a yellow line · WORK = a paper ticket in an open wagon.
- **The one hot thing:** the TRADE ASSISTER stop, with a second glass ring around it and a lit sign (1) · the heading under the agent's torch (2) · the red loop (3).
- **Type:** Saira Condensed 800 for every name and heading, Doto 900 (round dots) only for the lamp words. Both are in `@remotion/google-fonts`.
- **Character:** a small white enamel robot with a dark glass face, two sky-blue eyes, one ear dial with an antenna, and a round lamp on its chest. It carries a torch. COOK is the same robot in a chef's hat, TASTER in a navy conductor's cap.
- **What would MOVE well:** the light runs down the tube from TEST LOGIN and each ring comes on as it arrives · the train rides the bends and the camera travels with it · the torch light slides from heading to heading and the stop beside it turns yellow · a lamp comes on and its word runs in dot by dot · arrows run inside the red loop while the ticket goes round, then the red goes dark and the straight line turns green · the missing chatbot link is a gap in a tube: a new piece is clamped in and the light gets through · his webcam circle can sit on the line as one more ring.
- **Before building:** the slight angle of the map is one CSS line (the `transform` on `.map`); the board camera is flat, so the build adds that tilt or shows the map straight on. The glow is heavy to draw (about 1.3 s for one 1920x1080 frame in a headless browser), so bake the light on the wall into a picture.
