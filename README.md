# hip-joint-practice

CTPelvic1K CT 骨盆分割遮罩的髖臼方向幾何估計練習。僅供練習，不得用於臨床。

GitHub（public）：<https://github.com/a0988148626-hash/hip-joint-practice>

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25531593.svg)](https://doi.org/10.5281/zenodo.25531593)
（每個 GitHub release 都會由 Zenodo 自動存檔並各自分配一個 DOI；上面這個徽章永遠
指向最新的 release，見 `CHANGELOG.md`／Releases 頁面的版本歷史。這個 repo 也有一份
JOSS 投稿草稿，見 `paper/paper.md`——但先說清楚：這份草稿誠實定位成一個負面結果
記錄，不是宣稱方法可用，見下方「誠實評估」一節。）

含圖表的學習型文章：[`reports/results_explainer.html`](reports/results_explainer.html)
（下載後用瀏覽器開啟）／[線上圖表版](https://claude.ai/artifact/D5piBU7i1ziGxPovff7h1W)
（Claude artifact，private，僅限本人開啟）

另外兩個姊妹專案（`spine_screw_practice`、`disc-herniation-practice`）的總結報告
（這兩份是在這個 repo 之前做的，內容只涵蓋那兩個專案，不含這裡的髖臼結果）：
[`clinical_value_report.html`](https://github.com/a0988148626-hash/spine_screw_practice/blob/main/reports/clinical_value_report.html)
（下載後用瀏覽器開啟）／[線上圖表版](https://claude.ai/artifact/6GKndmb7xycSPwzeJzRCdV)
（Claude artifact，private，僅限本人開啟）／中文版 [Claude Docs 報告](https://claude.ai/artifact/1cYdG1sqAXp6rwiXxzuwUZ)
（private，僅限本人開啟）

這是 `spine_screw_practice`（VerSe CT 椎體分割＋螺釘路徑規劃）、`disc-herniation-practice`
（SPIDER MRI 椎間盤特徵＋突出分類）之後的第三個同系列練習專案，目標組織換成骨盆／髖臼，
延續同樣的方法論與誠實記錄風格。

## 專案定位（讀這段再往下看）

這是一個獨立的影像幾何演算法練習，**不是**任何真實手術機器人系統的準備工作，也不是臨床
工具。如果要類比到真實骨科手術機器人場景，對應的是 **MAKO**（Stryker）——術前 CT 建立
病人專屬骨盆/股骨 3D 模型，規劃髖臼杯角度（inclination/anteversion）與下肢長度/offset，
術中機械手臂把骨骼處理限制在規劃範圍內——**不是** ROSA Hip（Zimmer Biomet 明確標示
「No CT scan required」，用的是術前 X 光＋術中透視，不是 CT 分割流程），也**不是**達文西
（臨床用於泌尿科/婦科等軟組織微創手術，跟骨科的骨骼處理完全是不同產品線）。

## 資料來源與授權（已直接核對 Zenodo 與 Hugging Face 頁面，不是憑論文或鏡像站間接轉述）

- **資料集**：CTPelvic1K（Liu et al., *Deep Learning to Segment Pelvic Bones: Large-scale
  CT Datasets and Baseline Models*, IJCARS 2021, <https://doi.org/10.1007/s11548-021-02363-8>）
- **來源**：Zenodo <https://zenodo.org/records/4588403>（"Annotations and new collected
  clinical data in CTPelvic1K dataset"，License: **CC BY 4.0**，access_right: open，
  2026-12-22 直接開啟 Zenodo 頁面核對授權欄位原文確認，非僅憑論文或鏡像站轉述）
- **下載管道**：Hugging Face 鏡像 `MedOtter/CTPelvic1K`（<https://huggingface.co/datasets/MedOtter/CTPelvic1K>），
  其 dataset card 對授權範圍做過逐資料集的稽核記錄（見下方「重要限制」）

### 重要限制：CC BY 4.0 不是涵蓋整個 CTPelvic1K，只涵蓋這個子集

CTPelvic1K 由 7 個子資料集組成，其中 5 個（dataset1-5）的原始 CT 影像來自其他既有公開
資料集（KiTS19、BTCV Abdomen/Cervix、COLONOG、MSD），各自沿用自己上游的授權（例如
KiTS19 是 CC-BY-NC-SA 4.0），**Zenodo 這個 CC BY 4.0 授權只涵蓋這 5 個子資料集的標註遮罩
本身**，不涵蓋它們的原始影像。只有作者自建、新收案的 **dataset6（CLINIC，103 例）**與
**dataset7（CLINIC-metal，14 例）**，影像＋遮罩兩者都在這個 CC BY 4.0 授權範圍內。

**這個專案只使用 CLINIC ／ CLINIC-metal 這 117 例**（`scripts/download_ctpelvic1k_clinic.py`
的下載清單硬編碼只含這兩個子集），不碰 dataset1-5，避免誤用授權不乾淨的影像資料。

### 標籤定義（4-label 慣例，已用其中一份遮罩直接讀取像素值核對）

```
0 = 背景
1 = 薦椎（sacrum）
2 = 左髖骨（left hip bone）
3 = 右髖骨（right hip bone）
4 = 腰椎（lumbar vertebrae）
```

**沒有股骨／股骨頭標籤。** CTPelvic1K 的分割範圍僅止於骨盆（薦椎＋左右髖骨＋腰椎），
這代表本專案**無法**做下肢長度（leg length）或股骨偏移量（femoral offset）的幾何估計——
這兩項是 MAKO 實際規劃流程的一部分，但需要股骨影像，這個資料集沒有，不是這個練習疏漏，
是資料本身的範圍限制，誠實記錄在此，不在後面才發現。

**CLINIC-metal 子集可能不是「原生髖關節」。** 從命名判斷，這 14 例很可能本來就含有骨盆
區域的金屬植入物（可能是既有的髖關節置換、骨釘等），不保證是未經手術的原生解剖結構。
下方的人口統計結果會把 CLINIC 與 CLINIC-metal 分開列出，不混在一起平均。

## 方法：髖臼方向幾何估計（APP 座標系 + 球面擬合）

這個練習沒有重做分割（CTPelvic1K 已提供分割遮罩，這次直接使用，跟 `disc-herniation-practice`
用 SPIDER 既有遮罩算幾何特徵是同一種做法，跟 `spine_screw_practice` 自己從 CT HU 值重做
分割不同——髖骨是密度很高的皮質骨，HU 門檻分割本身不是這次想練習的新問題，重心放在
分割之後的幾何規劃這一層）。

### 1. 骨盆解剖平面（Anterior Pelvic Plane, APP）

髖臼杯角度（inclination／anteversion）在臨床文獻裡習慣相對於 APP 定義，而不是相對於
掃描機的任意座標系——因為病人在 CT 檢查台上的擺位（骨盆前後傾角）每次掃描都不一樣，
不校正到一個病人自己的解剖平面，角度數字就沒有可比性。

APP 由兩側 ASIS（anterior superior iliac spine，髂前上棘）與恥骨結節（pubic tubercle）
中點三點定義。`src/landmarks.py` 用的是粗略幾何近似，**不是訓練過的解剖標誌點偵測器**：

- **ASIS**：在每側髖骨遮罩的上緣（z 方向前 25%，對應髂骨翼區域）裡，取最前方（y 最大）的點
- **恥骨結節**：在每側髖骨遮罩的下緣（z 方向後 22%）裡，限制在骨盆中線（兩側 ASIS 連線
  中點的 x 座標）附近 28mm 以內，取最前方（y 最大）的點——第一版用「每側各自算 x 的
  百分位數」篩選中線附近的點，兩側各自篩選、互不參照，實測結果兩側恥骨結節的 x 座標常
  明顯不對稱（見下方「已知限制」），改成用兩側 ASIS 共同定義的中線為基準後有改善，但
  仍是粗略近似

### 2. 髖臼球面擬合

1. 用 6-connectivity 二值侵蝕找出髖骨遮罩的表面體素（`src/plan.py` 的 `surface_points`）
2. 在髖骨自身高度的中段 40%-75% 範圍內，取最外側（左髖骨取 x 最小、右髖骨取 x 最大）的
   表面點當種子點（髖臼大致位於髖骨的中段外側）
3. 以種子點為中心，抓取 38mm 半徑內的所有表面點，做線性最小二乘球面擬合（`fit_sphere`）
4. 髖臼開口方向：這些表面點是髖臼窩周圍的骨頭（球殼的大部分），唯獨髖臼開口（股骨頭
   嵌入處）沒有骨頭，所以「點雲重心→球心」再往外延伸的方向，就是開口方向的估計
   （`cup_axis_from_sphere`）

`tests/test_plan.py` 在合成的「挖掉一塊球冠的球面點雲」資料上驗證了球面擬合與開口方向
估計本身在幾何上是對的（球心/半徑誤差 <1.5mm，方向誤差 <18°）——這部分邏輯沒有問題，
下面會看到真實資料上的大誤差案例，根因在步驟 1-2 的 ROI／種子點選擇，不是球面數學本身。

### 3. 相對 APP 的角度

把髖臼開口方向投影到 APP 座標系（x=左右、y=頭尾、n=前後法向量），定義兩個角度
（`app_angles`，見 `src/plan.py` 內完整定義與公式）：

- **app_inclination**：開口方向偏離水平（外側）方向、往下傾的角度。0°＝完全朝外側，
  隨著往下傾的程度增加而變大
- **app_anteversion**：開口方向偏離冠狀面（APP 平面本身）、往前傾的角度

**重要聲明：這是本專案自訂的幾何角度定義，不是文獻上 Murray (1993) 的「radiographic
inclination/anteversion」**。Murray 的原始定義是在仰臥骨盆 X 光片的冠狀面上量測，
APP-based 角度與 radiographic 角度之間有一個額外的幾何轉換關係（查過文獻，這個轉換
牽涉骨盆傾斜角，沒有查到能直接驗證的封閉公式，為了不誤引用可能有誤的公式，這裡刻意
只定義並使用一個自己能完整推導、直接相對 APP 計算的角度，不冒然宣稱等同臨床慣用的
radiographic 角度）。數字量級用下方「跟文獻比對」驗證合理性，但角度的精確定義本身
跟文獻慣用定義不是同一套，使用時請以本專案程式碼裡的公式為準。

## 跟 spine 專案同一個結構性問題：沒有「正確答案」可以驗證

`spine_screw_practice` 最後放棄椎弓根安全角度比對，原因是沒有真正的椎弓根子結構標註，
純幾何操作走不出那個天花板。這裡出現同一種問題的變體：**這 117 例是未標記為病變的一般
CT 案例（不是刻意收案的髖關節疾病資料），沒有「這個髖臼的真實杯狀開口方向應該是幾度」
這種金標準可以拿來算誤差**——跟 VerSe 的椎體標註不同，CTPelvic1K 的標註到「整塊髖骨」
為止，沒有細到髖臼本身的方向。

因此這次的驗證策略改成：**跟解剖文獻報告的原生（未置換）髖臼方向常見範圍做合理性比對**，
不是算預測值跟金標準的誤差——這點必須在看任何數字之前先說清楚，不是看完數字才補充的
但書。

## 真實資料結果（117 例，CLINIC 103 + CLINIC-metal 14，誠實記錄含一次抓到的真實 bug）

### 第一次跑完就發現的真實 bug：APP 座標系的前後方向被悄悄翻轉

第一次跑完 117 例後，`app_inclination_deg`／`app_anteversion_deg` 兩個指標都明顯偏離
文獻範圍且變異極大，追查發現 `src/landmarks.py` 的 `anterior_pelvic_plane` 有一個
真實的程式錯誤：建立右手座標系時外積順序寫反（`cross(n_axis, x_axis)` 而不是
`cross(x_axis, n_axis)`），導致算出來的 `y_axis`（理論上應指向頭側）其實指向尾側；
原本的「修正」邏輯發現這個方向不對後把 `y_axis` 翻回頭側，但接著用翻轉後的 `y_axis`
重新推導 `n_axis`，這一步又把本來已經修正成指向前方的 `n_axis` 悄悄翻回指向後方——
兩次翻轉疊加，函式回傳的 APP 座標系看起來「有做檢查」，實際上前後方向是反的。修正
方式見 `src/landmarks.py` 目前的程式碼與 `tests/test_landmarks.py` 新增的迴歸測試
（直接斷言：給定教科書式的 ASIS／恥骨位置，回傳的座標系前後／左右／頭尾三軸方向必須
正確，且符合右手定則）。

修正後重新整批跑一次，`app_anteversion_deg` 的平均值從負的改成正的（符合文獻的方向），
但 `app_inclination_deg` 的平均值**仍然是負的**——這不是同一個 bug 的殘留，下面直接誠實
攤開最終數字跟結論。

### 最終數字（修正 APP 座標系 bug 後重跑）

| | CLINIC 左 (n=103) | CLINIC 右 (n=103) | CLINIC-metal 左 (n=14) | CLINIC-metal 右 (n=14) |
|---|---|---|---|---|
| 髖臼半徑 mean/median (mm) | 21.4 / 21.5 | 21.4 / 21.4 | 21.4 / 21.4 | 21.1 / 21.1 |
| app_inclination mean/median (°) | -9.9 / -4.4 | -13.1 / -18.4 | 0.6 / 7.4 | -18.3 / -24.2 |
| app_anteversion mean/median (°) | 11.3 / 15.5 | 7.1 / 3.8 | 9.9 / -1.3 | 14.2 / 31.2 |

**跟文獻範圍的合理性比對**（文獻引用見下方「數字來源」；共 234 側）：

| 指標 | 落在文獻引用範圍內的比例 | 正負號錯誤（理論上該是正值卻算出負值）的比例 |
|---|---|---|
| app_inclination（文獻範圍 31°-46°） | 3.8% | **55.6%** |
| app_anteversion（文獻範圍 14°-31°） | 9.4% | 42.7% |

### 誠實評估：這個方法目前不可靠，而且是同一類「沒有子結構金標準」的問題

**髖臼半徑估計是穩定、合理的**（21.1-21.4mm，std 僅約 1mm，所有子集/側別一致）——球面
擬合這部分邏輯本身用合成資料驗證過是對的（`tests/test_plan.py`），真實資料上也確實穩定
收斂到一個解剖上可信的數值範圍（雖然比文獻常引用的髖臼半徑 25-28mm 略小，可能是
`capture_radius_mm=38` 的擷取範圍沒有完整涵蓋到髖臼邊緣）。

**但角度估計（開口方向）不可靠**：

1. `app_inclination_deg` 有超過一半（55.6%）的側別算出**正負號就錯**（理論上原生髖臼
   應該朝下傾，數值該是正的，卻算出負值）——這不是變異大的雜訊問題，是系統性方向錯誤。
   只有 3.8% 落在文獻引用的 31°-46° 範圍內。
2. `app_anteversion_deg` 正負號錯誤比例較低（42.7%），只落在文獻範圍內 9.4%，整體仍然
   接近隨機。
3. 曾經嘗試過用「反覆以目前球心重新擷取局部點雲、重新擬合」的迭代法想穩定開口方向估計
   （未納入正式程式碼，見 `src/plan.py` 的 `cup_axis_from_sphere` docstring 與開發過程
   記錄），半徑估計確實變得更接近文獻值（~27-29mm），但角度估計的系統性問題沒有改善，
   代表問題不在「擷取範圍太小」，而在這個簡化幾何方法本身抓不到真正的髖臼開口方向。
4. **跟 `spine_screw_practice` 放棄椎弓根安全角度比對是同一類問題**：CTPelvic1K 的標註
   只到「整塊髖骨」，沒有髖臼本身的子結構標註，純幾何操作（找髖骨中段最外側表面、球面
   擬合、用點雲重心反推開口方向）在沒有真正髖臼邊緣標註或訓練過的解剖標誌點偵測器的
   情況下，這個練習就是做不到可靠的開口方向估計——跟 spine 專案的結論完全一致：這個
   驗證線需要真正的子結構標註資料（手動標註髖臼邊緣，或訓練專用分割模型），純幾何近似
   走不出這個天花板。

**這代表什麼、不代表什麼**：代表「APP 座標系 + 球面擬合」這個方法骨架本身是合理的起點
（半徑估計站得住腳，ASIS／恥骨結節的粗略偵測在大多數案例上也產生解剖上合理的
APP 座標系，詳見下方「限制」），抓到並修正了一個真實的程式 bug。但**不代表**這個方法
目前能給出可信的髖臼方向數字——角度估計的系統性失準已經誠實量化在上表，不宜拿來類比
MAKO 這類真實系統的規劃精度，停留在「練習」層級。

### 數字來源（文獻引用）

- 原生髖臼外展角（inclination/abduction）：90% 範圍 31°-46°，取自一般 CT 資料的髖臼
  方向研究（另一篇較小樣本研究報告平均 39°±4° SD）
- 原生髖臼前傾角（anteversion）：90% 範圍 14°-31°（同一研究，平均 23°±5° SD，範圍
  12°-39°）；另有教科書常引用的「臨床慣用目標範圍」40°-45°（inclination）／
  15°-20°（anteversion），兩組引用範圍有重疊但不完全一致，差異主要來自參考座標系
  （APP vs. 冠狀面）與量測姿勢（仰臥 CT vs. 站立 EOS）不同

## 使用方式

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 下載 CLINIC/CLINIC-metal 子集（~10GB，免費，CC BY 4.0）
python scripts/download_ctpelvic1k_clinic.py

# 批次跑髖臼方向估計
python batch_run.py --data-dir data/raw --out outputs/batch

# 統計摘要與文獻合理性比對
python tools/summarize_results.py --csv outputs/batch/batch_results.csv

# 單元測試（合成資料，不需要真實 CT）
pytest tests/
```

## 限制

- **髖臼開口方向（inclination／anteversion）估計目前不可靠**：55.6% 的側別 inclination
  正負號錯誤，只有 3.8% 落在文獻引用範圍內；anteversion 略好但仍接近隨機（9.4% 落在
  範圍內）。髖臼半徑估計相對穩定可信（見上方「真實資料結果」完整數據與誠實評估）。這跟
  `spine_screw_practice` 放棄椎弓根安全角度比對是同一類限制：沒有髖臼子結構的標註資料，
  純幾何方法做不到可靠的方向估計
- 沒有股骨標籤，下肢長度／offset 估計（MAKO 實際規劃流程的另一半）這個資料集做不到
- ASIS／恥骨結節偵測是粗略幾何近似，不是訓練過的解剖標誌點偵測器，在 CT 視野裁切到
  骨盆邊緣、或骨盆形狀不典型的案例上容易失準
- 髖臼球面擬合的種子點選擇（髖骨中段最外側表面點）在少數案例上會抓到非髖臼區域的
  表面（球面擬合數學本身已用合成資料驗證無誤，問題在 ROI 選擇，見上方「方法」一節）
- 本專案自訂的 APP 角度定義，不等同文獻慣用的 Murray radiographic inclination/anteversion
  定義，兩者間的精確轉換關係未查證到可靠公式
- CLINIC-metal 子集可能含有既有金屬植入物，不保證是原生解剖結構
- 沒有髖臼方向的金標準可供誤差驗證，只能做跟文獻範圍的合理性比對，不是準確度驗證
- 這 117 例是一般骨盆 CT，不是刻意收案的髖關節疾病／術前規劃資料集，人口統計結果不能
  直接類比成「術前規劃等級」的資料品質
