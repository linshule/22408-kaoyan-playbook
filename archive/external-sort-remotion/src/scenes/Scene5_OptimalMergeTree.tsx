import React from 'react';
import { interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { Background } from '../components/Background';
import { Header } from '../components/Header';
import { Subtitle } from '../components/Subtitle';
import { FormulaBox } from '../components/FormulaBox';
import { theme } from '../styles/theme';

export const Scene5_OptimalMergeTree: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  // 动画节点：
  // 0~250: 为什么长短不一时不能随便归并？引出 k 叉哈夫曼树与 WPL
  // 250~650: 考研死穴！严密推导是否需要补充【虚段】公式
  // 650~1080: 动态构建 3 叉最佳归并树，带权路径与 I/O 计算

  const step1Spring = spring({ frame: frame - 20, fps, config: { damping: 14 } });
  const step2Spring = spring({ frame: frame - 280, fps, config: { damping: 14 } });
  const step3Spring = spring({ frame: frame - 680, fps, config: { damping: 14 } });

  // 模拟归并树合并动画阶段
  const mergeLevel1 = frame > 720;
  const mergeLevel2 = frame > 880;

  return (
    <div
      style={{
        position: 'relative',
        width: '100%',
        height: '100%',
        overflow: 'hidden',
        fontFamily: theme.fonts.sans,
      }}
    >
      <Background />
      <Header
        sceneNum="05"
        title="神兵利器三：最佳归并树与虚段补充绝杀法则"
        subtitle="非等长段如何最省 I/O？考研送命考点：虚段判定公式全解析！"
      />

      <div
        style={{
          position: 'absolute',
          top: '125px',
          left: '60px',
          right: '60px',
          bottom: '120px',
          display: 'grid',
          gridTemplateColumns: '1.15fr 0.85fr',
          gap: '36px',
        }}
      >
        {/* 左侧：最佳归并树与补虚段可视化 */}
        <div
          style={{
            background: 'rgba(15, 23, 42, 0.85)',
            border: '1px solid rgba(56, 189, 248, 0.3)',
            borderRadius: '24px',
            padding: '24px 28px',
            boxShadow: '0 15px 35px rgba(0,0,0,0.5)',
            display: 'flex',
            flexDirection: 'column',
            justifyContent: 'space-between',
          }}
        >
          {/* 顶部标题与案例参数 */}
          <div
            style={{
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
              borderBottom: '1px solid rgba(255,255,255,0.08)',
              paddingBottom: '12px',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <span style={{ fontSize: '20px', fontWeight: 800, color: theme.colors.cyan }}>
                🌲 3 叉最佳归并树 (k = 3, 初始段数 r = 8)
              </span>
            </div>
            <div
              style={{
                fontSize: '13px',
                color: theme.colors.rose,
                background: 'rgba(244,63,94,0.15)',
                border: '1px solid rgba(244,63,94,0.3)',
                padding: '4px 10px',
                borderRadius: '6px',
                fontWeight: 700,
              }}
            >
              ⚠️ 必须先补虚段！
            </div>
          </div>

          {/* 归并树动态结构图 */}
          <div
            style={{
              height: '350px',
              display: 'flex',
              flexDirection: 'column',
              justifyContent: 'space-between',
              alignItems: 'center',
              position: 'relative',
            }}
          >
            {/* SVG 树枝连接线 */}
            <svg
              style={{
                position: 'absolute',
                top: 0,
                left: 0,
                width: '100%',
                height: '100%',
                pointerEvents: 'none',
                zIndex: 1,
              }}
            >
              {/* 根节点 到 中间层三个孩子 */}
              {mergeLevel2 && (
                <>
                  <line x1="50%" y1="46" x2="26%" y2="150" stroke="rgba(16, 185, 129, 0.45)" strokeWidth="2" />
                  <line x1="50%" y1="46" x2="50%" y2="150" stroke="rgba(16, 185, 129, 0.45)" strokeWidth="2" />
                  <line x1="50%" y1="46" x2="74%" y2="150" stroke="rgba(16, 185, 129, 0.45)" strokeWidth="2" />
                </>
              )}

              {/* 中间层“第1次归并17” 到 底层前三个叶子 (虚段0, 段1, 段2) */}
              {mergeLevel1 && (
                <>
                  <line x1="26%" y1="192" x2="16%" y2="280" stroke="rgba(56, 189, 248, 0.4)" strokeWidth="2" strokeDasharray="3 3" />
                  <line x1="26%" y1="192" x2="26%" y2="280" stroke="rgba(56, 189, 248, 0.4)" strokeWidth="2" />
                  <line x1="26%" y1="192" x2="36%" y2="280" stroke="rgba(56, 189, 248, 0.4)" strokeWidth="2" />
                </>
              )}
            </svg>
            {/* 顶层：最终归并根节点 */}
            <div
              style={{
                width: '140px',
                height: '46px',
                background: mergeLevel2
                  ? 'linear-gradient(135deg, rgba(16,185,129,0.4), rgba(5,150,105,0.3))'
                  : 'rgba(30, 41, 59, 0.4)',
                border: mergeLevel2 ? '2px solid #34d399' : '1px dashed rgba(255,255,255,0.2)',
                borderRadius: '12px',
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                justifyContent: 'center',
                fontFamily: theme.fonts.mono,
              }}
            >
              <span style={{ fontSize: '11px', color: theme.colors.emerald }}>最终全卷 (根)</span>
              <span style={{ fontSize: '18px', fontWeight: 900, color: '#fff' }}>
                {mergeLevel2 ? 'W = 120' : '???'}
              </span>
            </div>

            <div style={{ fontSize: '14px', color: theme.colors.textMuted }}>
              {mergeLevel2 ? '⬆️ 满 3 叉自底向上哈夫曼合并 ⬆️' : '⏳ 等待底层子树合并...'}
            </div>

            {/* 中间层：新合并生成结点 */}
            <div style={{ display: 'flex', gap: '30px', justifyContent: 'center' }}>
              <div
                style={{
                  width: '120px',
                  height: '42px',
                  background: mergeLevel1
                    ? 'rgba(56, 189, 248, 0.3)'
                    : 'rgba(30, 41, 59, 0.4)',
                  border: mergeLevel1 ? '2px solid #38bdf8' : '1px dashed rgba(255,255,255,0.15)',
                  borderRadius: '10px',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  fontSize: '14px',
                  color: '#fff',
                  fontWeight: 800,
                  fontFamily: theme.fonts.mono,
                }}
              >
                {mergeLevel1 ? '第1次归并: 17' : '待合并'}
              </div>
              <div
                style={{
                  width: '120px',
                  height: '42px',
                  background: 'rgba(30, 41, 59, 0.4)',
                  border: '1px solid rgba(255,255,255,0.15)',
                  borderRadius: '10px',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  fontSize: '14px',
                  color: theme.colors.textMuted,
                }}
              >
                段 4 (30)
              </div>
              <div
                style={{
                  width: '120px',
                  height: '42px',
                  background: 'rgba(30, 41, 59, 0.4)',
                  border: '1px solid rgba(255,255,255,0.15)',
                  borderRadius: '10px',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  fontSize: '14px',
                  color: theme.colors.textMuted,
                }}
              >
                段 5 (35)
              </div>
            </div>

            {/* 底层：叶子结点 (包含 1 个补充的虚段!) */}
            <div style={{ display: 'flex', gap: '10px', justifyContent: 'center', flexWrap: 'wrap' }}>
              {/* 核心高亮：虚段 */}
              <div
                style={{
                  background: 'rgba(244, 63, 94, 0.25)',
                  border: '2px solid #f43f5e',
                  borderRadius: '10px',
                  padding: '6px 10px',
                  display: 'flex',
                  flexDirection: 'column',
                  alignItems: 'center',
                  boxShadow: theme.shadows.glowRose,
                }}
              >
                <span style={{ fontSize: '10px', color: '#fecdd3', fontWeight: 700 }}>
                  🌟 虚段(补)
                </span>
                <span
                  style={{
                    fontSize: '16px',
                    fontWeight: 900,
                    color: '#fff',
                    fontFamily: theme.fonts.mono,
                  }}
                >
                  权 = 0
                </span>
              </div>

              {/* 真实叶子节点段 */}
              {[
                { name: '段1', w: 8 },
                { name: '段2', w: 9 },
                { name: '段3', w: 12 },
                { name: '段4', w: 16 },
                { name: '段5', w: 18 },
                { name: '段6', w: 22 },
                { name: '段7', w: 30 },
                { name: '段8', w: 35 },
              ].map((item, idx) => (
                <div
                  key={idx}
                  style={{
                    background:
                      idx < 2 && mergeLevel1
                        ? 'rgba(56, 189, 248, 0.25)'
                        : 'rgba(30, 41, 59, 0.6)',
                    border:
                      idx < 2 && mergeLevel1
                        ? '1px solid #38bdf8'
                        : '1px solid rgba(255,255,255,0.1)',
                    borderRadius: '8px',
                    padding: '6px 8px',
                    display: 'flex',
                    flexDirection: 'column',
                    alignItems: 'center',
                    fontFamily: theme.fonts.mono,
                  }}
                >
                  <span style={{ fontSize: '10px', color: theme.colors.cyan }}>{item.name}</span>
                  <span style={{ fontSize: '15px', fontWeight: 800, color: '#fff' }}>{item.w}</span>
                </div>
              ))}
            </div>
          </div>

          {/* 底部解构 */}
          <div
            style={{
              background: 'rgba(2, 6, 23, 0.7)',
              borderRadius: '12px',
              padding: '12px 18px',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              fontSize: '14px',
            }}
          >
            <span style={{ color: theme.colors.cyan, fontWeight: 700 }}>
              💡 补入【权值=0】的虚段后，第一次挑选：虚段(0) + 段1(8) + 段2(9) = 合并生成 17！
            </span>
            <span style={{ color: theme.colors.emerald, fontWeight: 700 }}>
              总段数 8 + 1 = 9 (符合满 3 叉)
            </span>
          </div>
        </div>

        {/* 右侧：考研绝杀·补虚段公式与判定逻辑 */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
          {/* 公式卡片 1：虚段判定公式 */}
          <FormulaBox
            title="考研死穴：虚段补充判别式"
            formula="(r - 1) mod (k - 1) = u"
            explanation="若余数 u = 0，说明恰好能构成满 k 叉树，不需要补虚段；若 u ≠ 0，说明第一层少人，必须补足 (k - 1 - u) 个长度为 0 的虚段！"
            badge="大题扣分重灾区"
            accentColor={theme.colors.rose}
          />

          {/* 公式卡片 2：总 I/O 读写量与 WPL */}
          <FormulaBox
            title="最佳归并树与总 I/O 换算"
            formula="归并总 I/O = 2 × WPL"
            explanation="每个初始段的读写次数正好是它在树中的深度 li。乘以 2 是因为每次归并都要 1 次读入内存 + 1 次写回外存！"
            badge="秒算利器"
            accentColor={theme.colors.amber}
          />

          {/* 避坑口诀 */}
          <div
            style={{
              background: 'linear-gradient(135deg, rgba(244,63,94,0.15), rgba(15,23,42,0.9))',
              border: '1px solid rgba(244,63,94,0.3)',
              borderRadius: '16px',
              padding: '16px 20px',
            }}
          >
            <div style={{ fontSize: '15px', fontWeight: 800, color: theme.colors.rose, marginBottom: '6px' }}>
              ⚠️ 考场致命警示：千万不要在最上方缺人！
            </div>
            <p style={{ fontSize: '13px', color: theme.colors.textSecondary, margin: 0, lineHeight: 1.5 }}>
              如果忘了补虚段，导致最后一趟才少并几个，相当于把很长的大段放在了树的深处多搬运了好几次，总
              I/O 就会巨亏！<strong>虚段必须在最初底层就与最小的几个段先合并</strong>！
            </p>
          </div>
        </div>
      </div>

      {/* 底部字幕 */}
      {frame < 300 && (
        <Subtitle
          text="置换选择切出的段长短不一，必须按哈夫曼树的思想贪心合并：短段先并，长段少搬！"
          highlightWords={['长短不一', '哈夫曼树', '短段先并，长段少搬']}
          teacherTip="本质逻辑"
          startFrame={0}
          durationFrames={300}
        />
      )}
      {frame >= 300 && frame < 720 && (
        <Subtitle
          text="考研超级死穴：(r - 1) % (k - 1) = u！若余数 u ≠ 0，必须补 (k - 1 - u) 个权值为 0 的虚段！"
          highlightWords={['(r - 1) % (k - 1)', '补 (k - 1 - u) 个', '虚段']}
          teacherTip="公式秒杀"
          startFrame={300}
          durationFrames={420}
        />
      )}
      {frame >= 720 && (
        <Subtitle
          text="虚段放在最底层先参与合并，保证后续每一次合并都是满 k 叉，总 I/O 等于 2 倍 WPL！"
          highlightWords={['满 k 叉', '总 I/O 等于 2 倍 WPL']}
          teacherTip="考场结论"
          startFrame={720}
          durationFrames={360}
        />
      )}
    </div>
  );
};
