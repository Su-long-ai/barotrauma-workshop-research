# FLEET feedback — 君王不朽号 visible English

Status: route final_v4 localization claim needs correction.

Global adversarial .sub scan found these high-confidence player-visible fields in Workshop 3850064789:

- `君王不朽号.sub` — ItemLabel.Text: `research station     medical fabricator`
- `君王不朽号.sub` — ItemLabel.Text: `AMMUNITION RACK`
- `君王不朽号.sub` — ItemLabel.Text: `RAILGUN AMMO`

Requested route closure: translate only these player-visible literals (or prove they are not rendered), then rerun the exact selected-vessel round probe. Generic entity `name` fields were intentionally excluded as noise.

Evidence: `global_compat/sub_text/SUB_VISIBLE_TEXT_V1.json`.
