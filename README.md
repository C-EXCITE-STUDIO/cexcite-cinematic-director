# 探激電影級三維製作導演
**C-EXCITE Cinematic Director · Codex Skill**

讓觀眾先看見一段扶手，再看懂一座塔，最後意識到自己離開了地面。這個技能把探激《凌霄 07》的跨尺度長鏡頭經驗整理成可以反覆檢查的製片流程。

[導演指令](skills/cexcite-cinematic-director/SKILL.md) · [製片手冊](skills/cexcite-cinematic-director/references/production.md) · [案例復盤](skills/cexcite-cinematic-director/references/lingxiao.md)

## 安裝到 Codex

在 Codex 中輸入

> $skill-installer 從 https://github.com/C-EXCITE-STUDIO/cexcite-cinematic-director/tree/main/skills/cexcite-cinematic-director 安裝這個技能。

也可以把本倉庫 skills 下的 cexcite-cinematic-director 整個資料夾複製到 ~/.codex/skills/，保留同名目錄的既有變更。在新會話中呼叫

> $cexcite-cinematic-director 為一支 6 秒的港口巨塔短片設計低成本預演。從護欄旁升高，最後看見整個港池。輸出逐幀攝影表、聲音節點和遮擋檢查清單。只使用本機。

## 跑一次攝影規劃

Python 3.10+，規劃工具只用標準庫。從倉庫根目錄執行

~~~sh
cd skills/cexcite-cinematic-director
python scripts/plan.py references/harbor.json take01
~~~

示例為 6 秒、24 fps。輸出 camera.csv 的 144 筆攝影資料與 manifest.json 的三段交接記錄。輸出目錄須為新路徑。以逐軸保形三次插值連接位置、注視點和焦距，頭尾速度為零。這不保證無碰撞或恆速。請在自己的 Blender 場景中驗證。工具不自動建模、啟動雲端或生成影片。

## 檢查成片

安裝支援 -fps_mode 的 FFmpeg 和 ffprobe，將兩者加入 PATH。以下以自己的 6 秒成片替換 harbor.mp4。

~~~sh
python scripts/qc.py harbor.mp4 --size 1920x1080 --fps 24 --frames 144 --audio
~~~

適用於首幀時間為零的整數固定幀率影片。核對首條視訊流的尺寸、平均幀率、解碼數量及顯示時間，時間誤差容許半個串流時間刻度。--audio 要求存在音軌。相鄰 64×36 灰階縮圖相同會列為待複查，靜止構圖也可能觸發。人工回看黑場、閃爍、音畫同步與高頻細節。工具不評判藝術品質。

## 來源與使用

方法受到 Blender 3D 導演台、白模轉實拍制片師與 Astra One-Shot Director 的啟發。本文及程式由探激獨立整理，無需另裝這三套技能。倉庫不提供第三方技能、影片或商用素材。公開供閱覽，未另授權再散布或商用。
