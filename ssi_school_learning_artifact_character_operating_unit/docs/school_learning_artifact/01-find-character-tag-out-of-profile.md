# Find Learning Artifacts with a Character Tag Out of Profile

> **Module:** `ssi_school_learning_artifact_character_operating_unit`\
> **Model:** `school_learning_artifact`\
> **Extends:** ssi_school_learning_artifact — model `school_learning_artifact`\
> **Menu:** School > Learning Artifacts > Learning Artifacts\
> **Actor:** user who can see the artifacts to clean up\
> **Requires:** `ssi_school_learning_artifact_character/11-tag-character`

## Pre-Condition

- **Record:** At least one learning artifact carries a character tag or indicator of a
  character profile that is limited to other operating units than the operating unit of
  the artifact. This happens on an old artifact tagged before the profile was limited to
  operating units.
- **Data:** The character profile lists its **Operating Units**
  (`ssi_school_character_operating_unit/school_character_profile/01-create`).
- **Access:** User can see the artifact; the data ownership group of the user decides
  which artifacts are visible.

## Flow

1. Open the **School > Learning Artifacts > Learning Artifacts** menu.
2. Click the **Filters** button of the search bar.
3. Select the **Character Tag Out of Profile** filter.

## Post-Condition

- The list shows only the artifacts that carry a character tag or indicator of a profile
  that is not valid for the operating unit of the artifact. A profile without operating
  unit is valid for every artifact, and an artifact without operating unit only accepts
  the profiles without operating unit.
- An artifact with clean tags is not listed.
- The artifacts found stay open and editable; the tags of other profiles that the user
  cannot see are kept when the artifact is saved. Cleaning them up is a data task done
  by a user that sees the profile.
- The choice of the **Dominant Character Tags**, **Secondary Character Tags**,
  **Dominant Character Indicators** and **Secondary Character Indicators** of an
  artifact lists only the tags and indicators of the profiles without operating unit and
  of the profiles that list the operating unit of the artifact, still narrowed by the
  indicator statuses of the grade type. A tag or indicator of another profile is
  rejected with an error message when the artifact is created or saved, also by import
  or API.
