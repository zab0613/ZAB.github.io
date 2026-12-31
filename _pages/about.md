---
permalink: /
title: ""
excerpt: ""
author_profile: true
redirect_from: 
  - /about/
  - /about.html
---

{% if site.google_scholar_stats_use_cdn %}
{% assign gsDataBaseUrl = "https://cdn.jsdelivr.net/gh/" | append: site.repository | append: "@" %}
{% else %}
{% assign gsDataBaseUrl = "https://raw.githubusercontent.com/" | append: site.repository | append: "/" %}
{% endif %}
{% assign url = gsDataBaseUrl | append: "google-scholar-stats/gs_data_shieldsio.json" %}

<span class='anchor' id='about-me'></span>

# 👋 About Me

I am currently a Ph.D. student in the **HKUST Coding Group, [Department of Electronic and Computer Engineering (ECE)](https://ece.hkust.edu.hk/) at [The Hong Kong University of Science and Technology (HKUST)](https://hkust.edu.hk/)**, under the supervision of [**Prof. Wai Ho MOW (繆偉豪)**](https://researchportal.hkust.edu.hk/en/persons/wai-ho-mow/).

I graduated from **Smart System Group, the School of Control Science and Engineering at [Shandong University (SDU)](https://www.sdu.edu.cn/) (山东大学控制科学与工程学院)** in 2025, with my master's degree, supervised by [**Prof. Shuaishuai Guo (郭帅帅)**](https://faculty.sdu.edu.cn/guoshuaishuai1/zh_CN/index.htm).

Since June 2024, I am a research intern at **Research and Development Center, [Sony (China) Limited](https://www.sony.com.cn/)**, under the supervision of **Dr. Haojin Li**.

<!-- TODO 可选：把你的导师名字加进来，例如
     advised by Prof. XXX, and previously worked with Prof. Yin Dai and Prof. Yueyang Teng at Northeastern University. -->

<!-- My research interests include **Generative Models**, **Multimodal Learning**, **Token Communication**, and **Federated Learning**. I have published **20+ papers**. My total <a href='https://scholar.google.com/citations?user={{ site.google_scholar_id }}'>Google Scholar citations: <strong><span id='total_cit'>—</span></strong></a> are updated automatically every day. You can also view my Google Scholar citation badge <a href='https://scholar.google.com/citations?user={{ site.google_scholar_id }}'><img src="https://img.shields.io/endpoint?url={{ url | url_encode }}&logo=Google%20Scholar&labelColor=f6f6f6&color=9cf&style=flat&label=citations&cacheSeconds=1800" alt="Google Scholar citations"></a>. -->
My research interests include **Generative Models**, **Multimodal Learning**, **Token Communication**, and **Federated Learning**. <a href="https://scholar.google.com/citations?user=GgnNtaMAAAAJ" style="text-decoration:none !important; border-bottom:none !important; display:inline-flex;"><span style="background:#555;color:white;padding:4px 8px;border-radius:4px 0 0 4px;">🎓 citations</span><span id="scholar_badge" style="background:#9cf;color:#333;padding:4px 8px;border-radius:0 4px 4px 0;">—</span></a>
<!-- My total <a href="https://scholar.google.com/citations?user=GgnNtaMAAAAJ">Google Scholar citations: <strong><span id="total_cit">—</span></strong></a> are updated automatically every day. -->


I am always happy to discuss research and open to collaboration — feel free to reach out by email.

# 🔥 News
- *2026.10*: &nbsp;🎉 Our paper [**Unifying Detection and Adaptation in Task-Free Continual Learning**](https://aclanthology.org/2026.findings-emnlp.721/) was published in **Findings of EMNLP 2026**. *(co-first author)*
- *2026.09*: &nbsp;🎓 I started my Ph.D. at [**HKUST**](https://hkust.edu.hk/), supervised by [**Prof. Wai Ho MOW**](https://researchportal.hkust.edu.hk/en/persons/wai-ho-mow/).
- *2026.08*: &nbsp;🎉 Our paper on [**Multimodal UAV Beam Prediction**](https://doi.org/10.1109/TVT.2026.3678249) was published in **IEEE Transactions on Vehicular Technology (TVT)**. *(corresponding author)*
- *2026.05*: &nbsp;🎉 Our paper [**Less Signals, More Understanding**](https://doi.org/10.1109/MWC.2026.3683850) was published online in **IEEE Wireless Communications**. *(first author)*
- *2026.04*: &nbsp;🎉 Our paper [**Spectral Efficiency-Aware Codebook Design for Task-Oriented Semantic Communications**](https://doi.org/10.1109/TWC.2026.3677460) was published in **IEEE Transactions on Wireless Communications (TWC)**. *(first author)*
- *2026.03*: &nbsp;📄 Our paper [**Semantic-Enabled 6G Communication**](https://doi.org/10.1109/MNET.2025.3547760) was published in **IEEE Network**.
- *2025.06*: &nbsp;🎓 I received my master's degree from [**Shandong University**](https://www.sdu.edu.cn/), ranking **1st out of 119** students.
- *2025.03*: &nbsp;🎉 Two of our papers were featured at the [**AAAI 2025 Workshop on Artificial Intelligence for Wireless Communications and Networking (AI4WCN)**](https://aaai2025-ai4wcn.webflow.io/).
- *2024.12*: &nbsp;🏆 As a **National Scholarship** recipient, I was invited to share my research experience at [**Shandong University**](https://www.ygb.sdu.edu.cn/info/1091/18555.htm).
- *2024.06*: &nbsp;💻 I joined the Research and Development Center at [**Sony (China) Limited**](https://www.sony.com.cn/) as a research intern under the supervision of **Dr. Haojin Li**.

# 📝 Publications

<sup>†</sup> **Equal contribution (co-first author).** &nbsp; <sup>✉</sup> **Corresponding author.** &nbsp; My name is shown in **bold**.

{% include publications.html %}

# 📖 Educations

<!-- TODO 确认年份：下面两段的起止时间是我根据论文署名时间推断的，请核对后再上线。 -->

- *2025.09 - now*, Ph.D. in Biomedical Engineering, State Key Laboratory of Natural and Biomimetic Drugs, Department of Biomedical Engineering, College of Future Technology, **Peking University**, Beijing, China.
- *2022.09 - 2025.06*, M.S. in Biomedical Engineering, College of Medicine and Biological Information Engineering, **Northeastern University**, Shenyang, China.

<!--
=====================================================================
下面三节等你的内容到了再打开。现在整段是 HTML 注释，不会渲染，
顶部导航里对应条目也已经注释掉了。
另外记得把 _data/navigation.yml 里对应三行一起取消注释。

# 🎖 Honors and Awards
- *2025* 你的获奖

# 💻 Internships
- *2024.06 - 2024.09*, 单位, 城市。

# 📚 Academic Services
- 会议审稿人 / 期刊审稿人

=====================================================================
-->
