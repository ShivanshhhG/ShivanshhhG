<img src="assets/hero.svg" width="100%" alt="Shivansh Goel · Cloud infrastructure and developer tools · Go, Python, Java and C++">

<p align="center">
  <strong>Open to software engineering internships</strong> &nbsp; · &nbsp;
  <a href="mailto:singaser78@gmail.com">Email me</a> &nbsp; · &nbsp;
  <a href="https://www.linkedin.com/in/shivansh-goel-667193380/">LinkedIn</a> &nbsp; · &nbsp;
  <a href="https://github.com/search?q=is%3Apr+author%3AShivanshhhG+is%3Amerged&amp;type=pullrequests">Merged PRs</a>
</p>

I’m **Shivansh**, a computer science student at Newton School of Technology in Bengaluru (B.Tech, 2025–2029). I contribute to Kubernetes and Apache projects. I like tracking down bugs that fail quietly, especially when the output looks correct at first glance.

## Selected contributions

| Project | What I changed |
| --- | --- |
| [Apache Arrow](https://github.com/apache/arrow/pull/54582) | Fixed a C++ Parquet reader that stopped at an empty page and silently skipped the remaining rows in a row group. |
| [Kubernetes Kueue](https://github.com/kubernetes-sigs/kueue/pull/20670) | Prevented MultiKueue from deleting running workloads when an upgrade moved a setting from an annotation into the workload spec. |
| [Apache Polaris](https://github.com/apache/polaris/pull/6276) | Fixed pagination in federated catalogs so invalid requests return a clear error and zero-sized pages end the listing. |
| [TamboUI](https://github.com/tamboui/tamboui/pull/592) | Added Kitty keyboard protocol support so terminal apps can tell Tab and Ctrl+I apart. |

## Inside the Arrow fix

<img src="assets/parquet.svg" width="100%" alt="Before the fix, reading stopped at an empty page. After the fix, the reader skips it and reads the next page.">

<details>
<summary><strong>Why did the writer produce an empty page?</strong></summary>

Some encoders can report a nonzero size even when they have no buffered values. With a small page limit, that estimate could trigger a write. The reader then treated the empty page as the end of the data.

I fixed both sides. The writer now checks for buffered values before writing a page. The reader skips empty pages so it can still read files produced by older writers.

[Read the discussion](https://github.com/apache/arrow/pull/54582) · [Review the C++ changes](https://github.com/apache/arrow/pull/54582/files)

</details>

## Explore my work

[Cloud scheduling](https://github.com/kubernetes-sigs/kueue/pulls?q=is%3Apr+author%3AShivanshhhG) · [Apache projects](https://github.com/search?q=org%3Aapache+author%3AShivanshhhG+is%3Apr&type=pullrequests) · [Developer tools](https://github.com/tamboui/tamboui/pulls?q=is%3Apr+author%3AShivanshhhG) · [Open pull requests](https://github.com/search?q=author%3AShivanshhhG+is%3Apr+is%3Aopen&type=pullrequests)

<details>
<summary><strong>Languages, tools and personal projects</strong></summary>

- **Systems and data** — Go, C++, Java, Python, PostgreSQL
- **Infrastructure** — Kubernetes, Docker, Linux, GitHub Actions
- **Web** — JavaScript, React, Node.js, HTML, CSS

Try [UNDERRUN](https://mini-boto.vercel.app) or the [QR code generator](https://qr-code-generator-gamma-bay.vercel.app). Browse the source for [UNDERRUN (MINI-BOTO)](https://github.com/ShivanshhhG/MINI-BOTO) and [QR Code Generator](https://github.com/ShivanshhhG/QR-Code-Generator).

</details>

## GitHub activity

<img src="assets/telemetry.svg" width="100%" alt="Contributions over the past year, total merged pull requests and contribution streaks">

<table>
  <tr>
    <td width="52%"><img src="assets/pulse.svg" width="100%" alt="Monthly contributions"></td>
    <td width="48%"><img src="assets/languages.svg" width="100%" alt="Languages in my own non-fork repositories"></td>
  </tr>
</table>

<sub>Updated nightly by <a href="https://github.com/ShivanshhhG/ShivanshhhG/actions/workflows/update-stats.yml">GitHub Actions</a> · <a href=".github/scripts/generate_profile.py">How the charts work</a></sub>
