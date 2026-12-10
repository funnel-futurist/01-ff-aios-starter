WHERE THIS SITS

Stage: technical base
Phase: Foundation
Consumes: a named tool or app, its account owner, an approved task and a spend owner
Produces: a value-free access map, a synthetic receiving exercise and an honest next proof step
Metric: provider-backed apps with a named payer, credential holder and recorded proof stage
Does not solve: provider eligibility, certification scoring or production acceptance
Feeds back into: the tools-and-access part of orientation and each credential-dependent installation

# Your keys: give one app the access it needs

Recommended teaching draft, December 10, 2026.
This expands the existing keys lesson in place.
The reviewed changes to the keys standard, `env_keys` skill and key registry were merged into the Starter source on December 10, 2026. That is a source change only: the Doppler route below stays a candidate custody path until its own qualification passes.
Follow the [Starter keys standard](https://github.com/funnel-futurist/01-ff-aios-starter/blob/d04a417e13d5ee39fd447512313a1880693613d1/00-standards/06_env_and_keys.md) and the specifically approved Keychain or encrypted host route for your task.
The synthetic exercise can be used without a Doppler account, installation or paid plan.

## 1. Start with the job the app must do

An app sometimes needs to use another company's service.
For example, a weather app might ask a weather provider for tomorrow's forecast.
An API (a documented way for software to ask another service for something) carries that request.
An API key (a secret credential that identifies the account making a request) can allow access and incur charges.
The account owner decides who may use it and for which job.

The goal is to let the weather app make its approved request while keeping the credential out of conversations, project history and unrelated apps.
Today, the Starter teaches a personal core `.env`, a password manager and encrypted host settings.
An approved Mac task can also use its existing Keychain route.
Doppler is being considered as an additional way to hold eligible company app credentials and supply them to a named program.
That proposal needs configuration and runtime evidence before anyone relies on it.

Every identifier in this lesson's worked example is invented.
The project is `lesson-weather-demo`, its development config is `dev`, and its only credential name is `LESSON_WEATHER_KEY`.
The exercise uses the public, non-secret text `training-only-not-a-secret`.
It never contacts a weather provider or Doppler.

## 2. Separate the credential from the settings

A secret is information whose possession can grant access, such as a password, API key or access token (a credential issued for specified permissions).
Configuration means the settings a program uses, such as its model choice or development environment.
Some settings are public; a connection address can still contain a password or private account information.
Check the whole value before calling a setting safe to share.

An environment variable is a named setting available inside a running process (one executing program).
For the example app, `LESSON_WEATHER_KEY` is the name; the credential stored under that name is the value.
The name can be documented when its context is safe.
The value stays within its approved custody and runtime path.

A `.env` is a local text file containing lines in the form `NAME=value`.
A compatible loader must read it; creating the file alone does not give an app its settings.
It is plain text, so a person or program that can read the file can read the credentials.
The current Starter permits one personal core `.env`, excluded from Git (the system that records project changes).
The tracked `.env.example` contains labels and empty values.
The agent must not open, search, source or print a real `.env`, even to discover its names.
Before creating a real `.env`, the person confirms that Git excludes it and follows the current [`env_keys` skill](https://github.com/funnel-futurist/01-ff-aios-starter/blob/d04a417e13d5ee39fd447512313a1880693613d1/.claude/skills/env_keys/SKILL.md).
Use its person-run presence check for real local credentials.

For the made-up tool, the shareable example is:

```dotenv
# Purpose: fictional weather lookup for the lesson
# Phase: technical onboarding practice
# Get it from: no provider; this exercise uses an invented value
# Cost: offline exercise; no requests or charges
# Owner: learner role in the fictional exercise
LESSON_WEATHER_KEY=
```

For a real key, preserve these five labels: Purpose, Phase, Get it from, Cost and Owner.
The Owner label identifies the account owner and payer when they differ.
For a dedicated app, also record the provider project and the exact host (the service or machine that runs the app).
Use its approved encrypted host setting rather than copying the app key into each person's `.env`.

## 3. Know what each store does

Custody means where a credential is held and who can retrieve it.
The [current Starter standard](https://github.com/funnel-futurist/01-ff-aios-starter/blob/d04a417e13d5ee39fd447512313a1880693613d1/00-standards/06_env_and_keys.md) remains the authority for the existing allowed stores.
The following table explains the candidate addition the standard now describes, without authorizing a move.

| Place | Its job | What the learner records |
|---|---|---|
| Provider account | Issues the credential and determines what it can do | Owner, purpose, scope and revocation route |
| Approved password manager | Holds a person's credentials and supports named sharing when needed | Authorized holder roles and access status |
| Personal core `.env` | Supplies personal local tools under the current Starter rule | Names and five labels; values remain private |
| Encrypted host settings | Supply a specific deployed app | App, environment, operator and presence status |
| Existing approved macOS Keychain path | Holds a credential on that Mac for an approved process to retrieve | Entry reference and approved process, without a value |
| Proposed Doppler project/config | Holds an app's settings for an approved retrieval or selected sync | Project/config, credential names, consumer and permissions |

Keychain is macOS's credential store, managed through Keychain Access.
A Keychain prompt is an access decision for the named requesting program.
Have the owner confirm the process and item before approving it.
An all-app access grant is broader than this lesson's task.
See [Apple's Keychain guide](https://support.apple.com/guide/keychain-access/kyca1083/mac).

The proposed Doppler bootstrap credential is the token that lets an approved program reach Doppler.
It must remain retrievable through the approved local or host custody path even before Doppler is reachable.
Putting that token only inside the config it unlocks would prevent the program from starting.
This proposal keeps the existing Keychain or host path available while the new route is qualified.

## 4. Understand workplace, project and config

Doppler calls the organization-level container a workplace.
A project groups the settings for one app or service.
An environment separates uses such as development, staging and production.
A config holds the actual settings for an environment or a branch of it.
The names `dev`, `stg` and `prd` are common defaults, not permission grants.
See [Create Project](https://docs.doppler.com/docs/create-project) and [Configs](https://docs.doppler.com/docs/root-configs).

Picture a locked supply cabinet in a workshop.
The workshop is the workplace, the cabinet is the app project, and a labeled drawer is its config.
The token is the access badge, and the running app is the worker allowed to collect a named supply.
A drawer label tells the worker where to look; the badge's actual permissions decide whether it opens.
The comparison ends there: software can copy a retrieved credential, so narrow access must be paired with safe code and logs.

For the fictional weather app, a development task selects `lesson-weather-demo/dev` explicitly.
Production belongs to a separate approved task and credential.
Choosing `--config dev` in a command does not restrict a broadly privileged token to development.
Least privilege means the credential grants only the resources and actions the job needs.
A read-only token lets a consumer retrieve settings without editing them.
Verify its actual scope and expiry; a token's display name is insufficient evidence.
[Doppler's API reference](https://docs.doppler.com/reference/api) distinguishes config-scoped service tokens from broader personal and CLI tokens.

Use a client-owned isolated vault or project for a client's credentials, with the client's named owner and task-scoped access.
Keep client credentials separate from FF's credentials and from every other client.
Review inherited permissions, referenced secrets and sync destinations before treating the separation as proved.
Features and permissions depend on the actual account; this lesson requires no paid tier or purchase.
If the available account cannot enforce the approved scope, keep the existing custody route and hold that integration.

## 5. Choose a retrieval route before installing anything

API-first means an approved program talks directly to Doppler's HTTPS API (its encrypted software interface).
A CLI (a command-line tool operated from a terminal) is an optional interface to the same service.
The API-first proposal needs no Doppler CLI installation.
An error saying `doppler: command not found` means that executable is unavailable; it says nothing about API access.

| Route | Why choose it | What still needs proving |
|---|---|---|
| Existing approved Keychain/host path | Keeps a known task working while the proposal is reviewed | Its current task authority and consumer behavior |
| Proposed API-first retrieval | Gives a reviewed program an explicit config and credential allowlist | Token metadata, helper review, denied access and safe runtime receiving |
| Optional CLI | Useful when the owner chooses it for a particular development workflow | Installation, authentication, scope, cache behavior and receiving for that workflow |

Declining or deferring the Doppler proposal leaves the existing approved route available.
Adopting the teaching text alone moves no credential and enables no integration.
The technical owner supplies the actual reviewed command and its approved inputs after qualification.
Do not construct a real helper command from this lesson's fictional names.

## 6. Follow the proposed API-first path

Runtime retrieval means the approved program obtains a credential when it needs to start or perform its authorized job.
The proposed sequence below is complete as a receiving procedure; execution waits for a reviewed runtime implementation and authorized configuration.
The metadata-only helper proposal stops at metadata checks.
It must neither retrieve secret values nor launch a consumer; any future runtime path needs its own review and receiving.

1. Name the app, task, account owner, payer, environment and exact required credential names in the value-free access map.
   Agree on the maximum requests, allowed action and stopping condition before testing a usage-billed provider.
2. Have the technical owner verify the existing token's type, project/config binding, permissions, expiry and authorized process access through a metadata-only receipt.
   An owner-reported development read/write token remains unverified until that receipt exists.
   Routine consumers should use a reviewed read-only scope once approved; this lesson replaces or revokes nothing.
3. Review the implementation for its specific job before giving it real access.
   It must accept only the approved project/config and credential allowlist, use the approved HTTPS endpoint, and reject a mismatch before retrieving values.
4. Have the approved process retrieve the bootstrap token from its existing Keychain or encrypted host custody.
   Keep it out of the command arguments, terminal output, chat, files and debugging traces.
5. Use Doppler's documented [List Names endpoint](https://docs.doppler.com/reference/secrets-names) for a names-only check where authorized.
   Select the exact project/config, leave dynamic secret issuance off, and account for managed names separately.
   Compare the names with the allowlist before runtime retrieval.
6. For the approved consumer, retrieve only the needed credential through the reviewed implementation.
   Doppler documents a [single-secret retrieval endpoint](https://docs.doppler.com/reference/secrets-get); its response contains values and must stay inside the approved process.
   A separately reviewed runtime implementation returns only sanitized status, then passes only the approved settings to one reviewed child process.
7. Have that child report required-name presence and its bounded result without printing environment variables or provider responses.
   A presence check proves a setting reached the process; any separately authorized provider request needs its own result and spend evidence.
8. Run a permitted denied-access check using a synthetic or approved test scope.
   An unauthorized config must produce a safe refusal and no child process, with no retry using a broader token or another identity.
9. Stop the test process and record the exact scope, outcome, time and next actor.
   Keep the old approved custody path until the owner accepts the new path and authorizes any later retirement.

The expected successful receipt contains only safe metadata, for example:

```text
SYNTHETIC EXAMPLE, NOT A DOPPLER RESPONSE
project=lesson-weather-demo config=dev
required_name=LESSON_WEATHER_KEY present=yes
unexpected_names=0
consumer=synthetic presence check result=completed
provider_requests=0
```

An HTTP success from the names endpoint proves neither permission to read a value nor successful app behavior.
Never return a raw API response as the proof packet.

## 7. Optional CLI reference

These are proposed reference commands from the [CLI guide](https://docs.doppler.com/docs/cli) and [Secrets Access Guide](https://docs.doppler.com/docs/accessing-secrets).
They were checked against the public documentation, not executed against an account for this lesson.
Use them only after the owner separately qualifies that CLI workflow and its authentication.

```sh
doppler secrets --only-names --project lesson-weather-demo --config dev
```

The expected result is names only, including any documented managed names.
Inspecting the command's flags matters because plain `doppler secrets` can display values.
For an approved synthetic-only config containing only the required test setting, the documented run pattern is:

```sh
doppler run --project lesson-weather-demo --config dev -- python3 -I -c 'import os; print("LESSON_WEATHER_KEY present=" + ("yes" if bool(os.getenv("LESSON_WEATHER_KEY")) else "no"))'
```

Expected output is `LESSON_WEATHER_KEY present=yes`.
This command supplies the selected config to the child; it is not a per-secret filter.
Use the reviewed API-first allowlist route when a config contains credentials the child must not receive.
Do not turn the child into a general shell that gives later unrelated commands the same access.

The lesson does not ask you to install, log in, paste a token or change a config.
It also does not use a CLI fallback result to prove fresh authorization.
Doppler documents that an encrypted fallback can retain previously fetched settings after token revocation; offboarding must address those copies and running processes too.
See [Service Tokens](https://docs.doppler.com/docs/service-tokens#revoking-service-tokens).

## 8. Keep GitHub sync direction explicit

GitHub is the service that hosts the project's version history and approved automation.
A sync copies selected settings between services.
Doppler's documented GitHub integration sends secrets from a selected Doppler config to a selected GitHub feature and target.
An optional GitHub environment is a deployment boundary, separate from the source config.
Adding, updating or removing a source secret can change the destination too.
Existing GitHub secret values cannot be read back through the normal API to establish a reverse sync.
See [Doppler's GitHub integration](https://docs.doppler.com/docs/github-actions).

Before approving a sync, the owner records its source config, exact repository or environment, feature, allowed names, collisions, deletion effects and recovery route.
In the fictional exercise, that would be `lesson-weather-demo/dev` to a disposable fictional repository's test environment only.
It is a paper example; create no repository or integration for it.
Authorization of the integration app alone proves no selected sync or receiving workflow.
Verify a harmless synthetic change at the intended target before considering any approved real consumer.

A later rollback can require stopping the sync, restoring the previously approved destination through its owner, and restarting the consumer.
Plan that before changing the source.
Deleting an actual credential or config to see what happens is outside this lesson.
No client secret value belongs in a repository file, issue, Typeform, ClickUp task, Slack message or training recording.
[GitHub's secrets guide](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets) describes the separate repository, environment and organization secret stores.

## 9. Keep charges and access under control

Who pays, who holds the credential, which provider project owns it and which host uses it are separate questions.
Use personal keys for personal work where the provider permits them, and dedicated credentials for apps.
Named sharing through the approved password manager remains the current route when separate credentials are unavailable.
Record the holder roles in the local instance's key registry, which follows the [Starter template](https://github.com/funnel-futurist/01-ff-aios-starter/blob/d04a417e13d5ee39fd447512313a1880693613d1/00_AIOS/systems/key_registry.md) and contains names and statuses only.

An alert tells you spending crossed an amount; calls can continue.
An enforced limit is a provider control intended to reject further usage at its recorded boundary.
Confirm whether it covers a key, project or organization and whether enforcement is enabled.
Accounting delays can allow overage, so record the approved request budget and the person watching usage.
Where no enforced limit exists, label it `alert only: no enforced limit` and name that person.
Any existing assessed cap requirement keeps its own adopted rule; this lesson adds no score or exception.

A prepayment receipt proves a purchase, while usable credit needs a separate balance check.
An automatic reload limit controls reload purchases rather than guaranteeing a per-request spending stop.
Likewise, a maximum number of projects linked to a billing account is an account association constraint, separate from a model service's spending cap.
An observed project-link error establishes only that account's observed result.
The owner can consider an already billed scoped project, a provider quota request, a separately controlled account or deferring the app.
Changing a live project's billing association requires its own authority.
These distinctions continue the existing lesson's billing example; consult [Cloud Billing project links](https://docs.cloud.google.com/billing/docs/how-to/modify-project), [Gemini billing](https://ai.google.dev/gemini-api/docs/billing) and [budget alerts](https://docs.cloud.google.com/billing/docs/how-to/budgets) for the chosen provider.

Store presence, a successful models-list call, one minimal model response and a full app result establish different stages.
A minimal response proves only that bounded credential/model/request worked at that moment.
Full app quality checks and spend readback still need evidence.
Record the strongest stage actually observed and diagnose a failure before repeating billed requests.

## 10. Diagnose a refusal without exposing the credential

| Observed result | What it establishes | Safe next step |
|---|---|---|
| CLI command missing | That executable is unavailable | Continue the approved API-first route; optional installation is a separate owner choice |
| Keychain request denied | The requesting process lacks approved access | Stop that retrieval and ask the custody owner to check the named process and item |
| Required name absent | The expected name was not found in the selected scope | Check the approved map, spelling and config; keep the consumer stopped |
| Authentication or permission failure | That request was refused | Record sanitized status only; owner checks token type, expiry and scope |
| Unexpected names or scope mismatch | The intended boundary was not met | Hold retrieval; technical owner narrows the design without exposing values |
| Rate limit or temporary service failure | The request did not complete normally | Follow the approved bounded retry policy and stop when its limit is reached |
| Presence passes, provider request fails | The process received a setting; the provider operation remains unproved | Check the approved endpoint, permission, model, funding and safe error category with the owner |
| Old process still works after revocation | It may hold an earlier credential or cache | Stop it, address approved caches and revoke the underlying provider credential when authorized |

Doppler documents HTTP response categories and rate limiting in its [API reference](https://docs.doppler.com/reference/api).
A particular missing or forbidden resource can be reported differently by different endpoints.
Record the actual sanitized status instead of promising that every denial will be HTTP 403.
Leave headers, token fragments, full URLs with private identifiers, environment dumps and response bodies out of teaching evidence.

## 11. Rotate and offboard deliberately

Rotation replaces an existing credential with a new one and retires the old credential.
Offboarding removes the access a person or process no longer needs.
Removing a Doppler reader does not revoke the weather provider key it may already have retrieved.

For a planned authorized rotation, list every approved consumer and sync target first.
Have the owner issue and store a replacement, update one scoped consumer, restart it, and verify its bounded result.
Then have the owner revoke the old provider key and prove the old path is refused without displaying either value.
Update registry status, approved copies, caches and remaining consumers through their owners.
Retain a recovery route using an approved replacement; never restore a compromised key.

For offboarding, remove the departed holder's approved grants and tokens, review inherited access and syncs, and rotate shared credentials they could retain.
Stop their consumers and address local copies under the custody and retention rules.
Record revocation and denial evidence separately from the access-removal request.
An exposed credential needs prompt containment through its owner; stop sharing it and arrange provider revocation or replacement under the incident procedure.
Do not keep a leaked key active merely to preserve the normal planned-rotation sequence.

## 12. Engineer onboarding before the first credential-dependent install

The installer and account owner complete this short access brief together before that installation.
Use the existing onboarding task; it holds metadata and links, never secret values.

| Input | Example using fictional metadata | Receiving check |
|---|---|---|
| Task and owner | Weather preview; learner role | Owner confirms the exact allowed action |
| Custody and client boundary | Client-owned isolated store; synthetic practice only | No FF or other-client credential enters the task |
| Scope and names | `lesson-weather-demo/dev`; `LESSON_WEATHER_KEY` | Only the agreed scope and names are available |
| Retrieval route | Existing approved route, or proposed reviewed API-first route | Actual command and helper revision are supplied by the technical owner |
| Consumer and logs | One presence-check process | Sanitized result; zero values or unrelated settings |
| Spend and stop | Offline exercise; zero provider requests | Any real request waits for its own budget and authority |
| Reversal and end of access | Stop child; owner removes temporary access | Receiving and denial are observed, with next actor recorded |

The learner explains who can revoke access and where to report a refusal without pasting credentials.
If the brief is incomplete, continue reading and synthetic practice while that installation waits.
Course completion and certification do not authorize production access.
Dedicated sales staff keep their existing role pathway; this lesson creates no extra course prerequisite for them.

## 13. Receive the lesson with an offline exercise

Use a blank private practice directory and Python 3, if already available.
If it is unavailable, read the expected results with the reviewer; install nothing as part of this exercise.
Save the code below as `lesson_fixture.py` in that directory.
It uses only built-in Python modules, reads no local credential file or Keychain, and opens no network connection.
The child receives a newly constructed environment rather than the parent's settings.
The Python mechanics follow the official [subprocess reference](https://docs.python.org/3/library/subprocess.html) and [isolated-mode reference](https://docs.python.org/3/using/cmdline.html#cmdoption-I).

```python
"""Offline teaching fixture. No Doppler or provider behavior is tested."""
import subprocess
import sys

NAME = "LESSON_WEATHER_KEY"
FAKE = "training-only-not-a-secret"
scope = ("lesson-weather-demo", "dev")
mode = sys.argv[1] if len(sys.argv) == 2 else "help"
if mode == "names":
    print(NAME)
elif mode in {"run", "missing", "wrong-config", "wrong-project", "revoked", "extra"}:
    requested = (scope[0], "prd") if mode == "wrong-config" else scope
    if mode == "wrong-project":
        requested = ("lesson-other-demo", "dev")
    if requested != scope or mode == "revoked":
        print("SYNTHETIC DENIED; child_started=no")
        raise SystemExit(3)
    settings = {} if mode == "missing" else {NAME: FAKE}
    if mode == "extra":
        settings["LESSON_UNEXPECTED_NAME"] = FAKE
    if set(settings) - {NAME}:
        print("unexpected_names=1; child_started=no")
        raise SystemExit(5)
    if not settings.get(NAME):
        print(NAME + "=missing; child_started=no")
        raise SystemExit(4)
    child = 'import os; print("LESSON_WEATHER_KEY present=" + ("yes" if bool(os.getenv("LESSON_WEATHER_KEY")) else "no")); print("unexpected_names=" + str(len(set(os.environ) - {"LESSON_WEATHER_KEY", "LC_CTYPE", "__CF_USER_TEXT_ENCODING"})))'
    result = subprocess.run([sys.executable, "-I", "-c", child], env=settings, capture_output=True, text=True, timeout=5)
    print(result.stdout, end="")
    if result.returncode:
        print("child_result=failed; details withheld")
    print("provider_requests=0")
    raise SystemExit(result.returncode)
elif mode == "offboard":
    running_copy = {NAME: FAKE}
    grant_active = False
    print("new_retrieval=" + ("allowed" if grant_active else "denied"))
    print("existing_copy_present=" + ("yes" if NAME in running_copy else "no"))
    running_copy.clear()
    print("after_stopping_fixture_copy=absent")
    print("provider_revocation=not_tested")
else:
    print("Choose: names run missing wrong-config wrong-project revoked extra offboard")
    raise SystemExit(2)
```

On macOS, Python can add `LC_CTYPE` and `__CF_USER_TEXT_ENCODING` for language and text handling.
The child allows those two platform names alongside the fictional key, and counts every other name as unexpected.
The fixture supplies no inherited parent settings.
Run each command separately from the directory containing that file.
Every refusal below is a simulated policy result, with a deliberate nonzero exit code.

| Command | Expected output | Pass or fail for this exercise |
|---|---|---|
| `python3 -I lesson_fixture.py names` | `LESSON_WEATHER_KEY` | Pass if only the name appears |
| `python3 -I lesson_fixture.py run` | Presence `yes`, unexpected names `0`, provider requests `0` | Pass if the child gets only the intended test setting |
| `python3 -I lesson_fixture.py missing` | Missing; child not started; exit 4 | Pass if missing input stops the consumer |
| `python3 -I lesson_fixture.py wrong-config` | Synthetic denied; child not started; exit 3 | Pass if production is refused |
| `python3 -I lesson_fixture.py wrong-project` | Synthetic denied; child not started; exit 3 | Pass if another project is refused |
| `python3 -I lesson_fixture.py revoked` | Synthetic denied; child not started; exit 3 | Pass if a revoked grant cannot start a new consumer |
| `python3 -I lesson_fixture.py extra` | One unexpected name; child not started; exit 5 | Pass if the allowlist rejects extra input |
| `python3 -I lesson_fixture.py offboard` | New retrieval denied; existing copy present; after stopping copy absent; provider revocation not tested | Pass if the learner distinguishes grant removal from removing existing copies |

Save the command, sanitized output, exit code and your explanation in the existing private training evidence location.
Explain why the successful presence check proves neither a real token's permissions nor a paid provider request.
Then name the custody owner, spend owner and revocation action in the fictional example.
The reviewer checks the observed results against this table and records any gap for revision.
This practice adds no scored certification criterion and establishes no actual Doppler canary, migration, sync or client acceptance.

For a billing discussion, keep the same fictional app: a payment receipt is present but usable credit is still absent.
Explain why the app must wait, which owner checks the balance, and how an alert differs from an enforced cap.
No provider request is needed to answer it.

## 14. Record the stage you actually reached

| Stage | Evidence needed | Next actor |
|---|---|---|
| Teaching draft prepared | Complete lesson and checked synthetic exercise | Independent lesson reviewer |
| Custody source merged | Exact standard, skill and registry amendments approved and merged together | Standards owner |
| Configuration qualified | Actual scope, permission, expiry and process metadata | Technical and custody owners |
| Runtime received | Exact approved consumer, success and denied-access receipts, safe logs and spend boundary | Consumer owner |
| Sync received, if applicable | Selected source/target, collision and deletion checks, actual target result | Integration owner |
| Installation accepted | Its own complete operational receiving evidence | Client or accountable acceptance owner |

The teaching draft and the custody source change have reached their stages as source only.
Configuration access and expiry, runtime, the synthetic canary, sync, consumer migration, retirement and independent learner acceptance remain pending their own evidence.
Take the next action for the stage you can prove, using the existing onboarding task and approved custody path.
