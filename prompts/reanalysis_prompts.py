from __future__ import annotations

REANALYSIS_SYSTEM_PROMPT_ADDENDUM = """\
This is a comparative re-analysis. You have access to:
1. The original analysis result
2. The specific changes the candidate made to their profile
3. The updated profile content

Your re-analysis should:
- Reflect the actual changes made in the new scores
- Explicitly mention improvements achieved in the 'strengths' of affected sections
- Keep the same action_id numbering scheme but only list remaining/new actions
- The scores.current_total should reflect the new state AFTER the changes
- The scores.projected_total reflects what can still be achieved
"""
