# Using the skills

## Download an individual skill

Choose a skill from the [front-page catalogue](../README.md#choose-an-experience). Open [GitHub Releases](https://github.com/Elderwell-Initiative/elderwell-chatgpt-skills/releases), expand Assets on the release you want, and download that skill's individual ZIP file. Leave the individual ZIP intact for installation.

Each package includes its own `SKILL.md` and supporting references, assets and metadata. You can inspect the source in GitHub before installation; checking the files or asking an AI host to review them is informative but not a guarantee of safety.

## Install through ChatGPT Work

Start a new ChatGPT **Work** conversation, attach the selected individual skill ZIP without extracting it, and ask ChatGPT to review and install or update the skill. Follow any confirmation steps, then check the reported installation result. Installation requires an account with Skills access. If your account offers a Skills page, you can also choose **Add → Upload from your computer**. See [OpenAI's Skills guide](https://help.openai.com/en/articles/20001066-skills-in-chatgpt) for availability and installation options. An uploaded attachment alone does not prove that a skill was installed persistently.

After installation, ask for the skill by name and state your interest. For example:

- “Use Elderwell Philosophical Mentor to help me explore forgiveness and reconciliation.”
- “Use Elderwell Mysteries and Dilemmas to start an advanced mystery with no hints.”
- “Use Elderwell News Currents to research significant developments in climate science.”
- “Use Elderwell Differential Diagnosis Studio to start a Beginner fictional case for general differential reasoning.”

Research-oriented skills need access to current sources. Skills that maintain case, game or review records need a suitable file-saving capability for that functionality. If a capability is absent, the host should state the limitation rather than claim research or saving occurred.

## Maintain the source

Changes to installed skills do not automatically update this repository, and repository edits do not automatically update installed skills. Review and transfer changes deliberately. The source manifest records the current packaged files; refresh its fingerprints when those files change.

Each package’s `agents/openai.yaml` points both icon fields to `./assets/stacked-stones.svg`. Whether a host displays that icon depends on its metadata support and caching.

## Response time, model choice and voice

See the front-page [response-time and model guidance](../README.md#response-time-and-choosing-a-model) and [Voice interaction limitation](../README.md#voice-interaction-important-limitation). **Live Voice is not recommended for Elderwell skills** because testing showed departures from established case facts. Use normal text interaction, or speech-to-text dictation submitted through a normal text conversation. Check current host instructions and saved case records rather than assuming consistent access or fidelity across modes.
