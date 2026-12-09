# Live website screenshots

Captured from [MediaMatch AI on Render](https://mediamatch-ai.onrender.com) on **December 8, 2026**, using the existing public interface. These are actual browser captures, without generated UI, mock results, or changes to application styling.

The current form clears its values after a submission, so the results captures show empty fields. Inputs are recorded below.

| File | Captured state | Submitted inputs |
| --- | --- | --- |
| [homepage.jpg](homepage.jpg) | Initial recommendation form and placeholder | None |
| [recommendations.jpg](recommendations.jpg) | Five multiple-title results | `Naruto, Death Note`; no written request or filters |
| [filtered-recommendations.jpg](filtered-recommendations.jpg) | Five combined-input results meeting the filters | Titles: `Naruto, Death Note`; request: `A dark mystery anime with a clever main character`; type: `TV`; minimum rating: `7`; maximum episodes: `24`; required genre: `Mystery`; excluded genres: `Comedy, Romance` |
| [invalid-title.jpg](invalid-title.jpg) | Inline unknown-title feedback | `Narutoooo`; no other inputs |

The filtered screenshot displays Shiki, Kemono Jihen, Paranoia Agent, Kakegurui, and Blast of Tempest. Each is TV, has rating at least 7, has no more than 24 episodes, includes Mystery, and excludes Comedy and Romance.

These images demonstrate interface behavior and displayed metadata, not human-rated recommendation quality. Rankings may change if code, data, backend behavior, or inputs change.

![MediaMatch AI recommendation form](homepage.jpg)

<details>
<summary>View five filtered recommendations</summary>

![Five filtered recommendations](filtered-recommendations.jpg)

</details>

<details>
<summary>View invalid-title feedback</summary>

![Invalid-title feedback](invalid-title.jpg)

</details>

