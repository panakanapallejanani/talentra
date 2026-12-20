# Competitor coverage benchmark (docket section 4) - owner Member B
**Verify the competitor columns against the live Naukri, Monster and LinkedIn screens before the panel** (public product surface, as known at time of writing; not re-checked from this environment).
Verdict: Match / Exceeds / Falls short.

| Data element | Naukri | Monster | LinkedIn | Talentra v1 | Verdict |
|---|---|---|---|---|---|
| Headline, summary | resume headline, profile summary | resume headline | headline, About | `candidate_profile.headline`, `summary` | Match |
| Employment, education | yes | yes | yes | `candidate_work_experience`, `candidate_education` with date CHECKs | Match |
| Skills with proficiency | IT skills: version, last used, experience | skills list | skills + endorsements | `candidate_skill` (proficiency, years, last used), canonical/alias skills | Match; no endorsements (falls short) |
| Certifications | yes | yes | licences and certifications | `candidate_certification` | Match |
| Languages | proficiency | yes | yes | `candidate_language` with read/write/speak | Match |
| Projects | yes | limited | projects | `candidate_project` incl. gig projects linked to assignments | Exceeds |
| Preferences (locations, notice, pay) | preferred locations, notice, CTC | desired location / salary | open-to-work | `candidate_preferred_location`, `notice_period_days`, salary range + disclosure state | Match |
| Verification | verified phone/email | email | phone / ID verification | phone `verified_at`, `candidate_identity_verification` (token only) | Match |
| Profile completion, activity | completion % | limited | profile strength | `profile_completion_pct`, `candidate_activity_log` | Match |
| Recommendations, connections, followers | no | no | yes | not modelled | Falls short (deliberate; social graph out of scope) |
| Resume versions and builder | upload, builder | builder | upload | `resume_version` + `resume_template` | Match |
| Assessments, courses | learning links | limited | learning | `assessment`, `candidate_assessment`, `course`, `course_enrolment` | Match |
| Employer company profile | company page, verification | company profile | company page | `organisation` (hierarchy), locations, identifiers, verification | Exceeds (tax ids, hierarchy) |
| Employer posting detail | positions, questionnaire, consultant posting | posting | job post, screening questions | `job_requirement`, `job_position`, questionnaire, consultant openness | Match |
| Gig marketplace | limited | no | services marketplace (limited) | full gig subsystem with overlap rule and external earnings | Exceeds |
| Licences, seats, devices | enterprise plans | enterprise plans | seat licences in Recruiter | licence, seat, device, session with DB-enforced limits | Exceeds |
| Company reviews, salary benchmarks | AmbitionBox integration | salary tools | salary insights | Tier 3 omitted | Falls short (decision recorded) |
