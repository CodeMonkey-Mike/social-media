"""title_card_pause.py: how long the voice stops for a chapter's title card, when a video doesn't say.

It is below the stages, because more than one needs it: the plan counts these seconds in the video's length, and the build
bakes them into the spine.
"""

DEFAULT_CARD_PAUSE = 1.5   # Mike's ruling on kaspa-vprogs (>= the 1 s readable minimum)
