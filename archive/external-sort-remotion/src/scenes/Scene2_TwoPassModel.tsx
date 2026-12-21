import React from 'react';
import { interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { Background } from '../components/Background';
import { Header } from '../components/Header';
import { Subtitle } from '../components/Subtitle';
import { FormulaBox } from '../components/FormulaBox';
import { theme } from '../styles/theme';

export const Scene2_TwoPassModel: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  // 阶段 1 和 阶段 2 卡片弹簧动画
  const p1Spring = spring({ frame: frame - 10, fps, config: { damping: 14 } });
  const p2Spring = spring({ frame: frame - 180, fps, config: { damping: 14 } });
  const formulaSpring = spring({ frame: frame - 380, fps, config: { damping: 14 } });

  // 模拟初始归并段生成的动画效果
  const runActiveIdx = Math.min(3, Math.floor((frame - 30) / 35));

  // 归并树向上汇聚的动画效果 (2路归并演示)
  const mergeProgress = interpolate(frame, [240, 360], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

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
        sceneNum="02"
        title="外部排序两阶段模型与 I/O 精确核算法则"
        subtitle="生成初始归并段 + 多路平衡归并，考研必考算分大公式全拆解！"
      />

      <div
        style={{
          position: 'absolute',
          top: '130px',
          left: '60px',
          right: '60px',
          bottom: '120px',
          display: 'grid',
          gridTemplateColumns: '1.2fr 0.8fr',
          gap: '36px',
        }}
      >
        {/* 左侧：生动的两阶段流程动画 */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
          {/* Phase 1 卡片 */}
          <div
            style={{
              background: 'rgba(15, 23, 42, 0.85)',
              border: '1px solid rgba(56, 189, 248, 0.3)',
              borderRadius: '20px',
              padding: '24px 28px',
              boxShadow: '0 10px 30px rgba(0,0,0,0.4)',
              transform: `scale(${p1Spring})`,
              opacity: p1Spring,
            }}
          >
            <div
              style={{
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center',
                marginBottom: '16px',
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                <span
                  style={{
                    background: '#0284c7',
                    color: '#fff',
                    borderRadius: '8px',
                    padding: '4px 10px',
                    fontSize: '15px',
                    fontWeight: 800,
                  }}
                >
                  阶段一
                </span>
                <span style={{ fontSize: '20px', fontWeight: 800, color: theme.colors.cyan }}>
                  生成初始归并段 (Initial Runs)
                </span>
              </div>
              <span
                style={{
                  fontSize: '14px',
                  color: theme.colors.amber,
                  background: 'rgba(251,191,36,0.15)',
                  padding: '4px 10px',
                  borderRadius: '6px',
                  fontFamily: theme.fonts.mono,
                  fontWeight: 700,
                }}
              >
                I/O 开销：读 N 块 + 写 N 块 = 2N 次
              </span>
            </div>

            {/* 生成初始段动态视觉 */}
            <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
              <span style={{ fontSize: '14px', color: theme.colors.textMuted }}>内存快排生成：</span>
              <div style={{ display: 'flex', gap: '12px', flex: 1 }}>
                {['段 1 [有序]', '段 2 [有序]', '段 3 [有序]', '段 4 [有序]'].map((run, i) => (
                  <div
                    key={i}
                    style={{
                      flex: 1,
                      height: '46px',
                      background:
                        i <= runActiveIdx
                          ? 'linear-gradient(135deg, rgba(14,165,233,0.3), rgba(2,132,199,0.2))'
                          : 'rgba(30, 41, 59, 0.4)',
                      border:
                        i <= runActiveIdx
                          ? '2px solid #38bdf8'
                          : '1px dashed rgba(255,255,255,0.15)',
                      borderRadius: '10px',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      color: i <= runActiveIdx ? '#fff' : theme.colors.textMuted,
                      fontSize: '14px',
                      fontWeight: 700,
                      boxShadow: i === runActiveIdx ? theme.shadows.glowCyan : 'none',
                    }}
                  >
                    {run}
                  </div>
                ))}
              </div>
              <span style={{ fontSize: '15px', color: theme.colors.cyan, fontWeight: 700 }}>
                共 r 段
              </span>
            </div>
          </div>

          {/* Phase 2 卡片 */}
          <div
            style={{
              background: 'rgba(15, 23, 42, 0.85)',
              border: '1px solid rgba(16, 185, 129, 0.3)',
              borderRadius: '20px',
              padding: '24px 28px',
              boxShadow: '0 10px 30px rgba(0,0,0,0.4)',
              transform: `scale(${p2Spring})`,
              opacity: p2Spring,
              flex: 1,
              display: 'flex',
              flexDirection: 'column',
              justifyContent: 'space-between',
            }}
          >
            <div
              style={{
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center',
                marginBottom: '14px',
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                <span
                  style={{
                    background: '#059669',
                    color: '#fff',
                    borderRadius: '8px',
                    padding: '4px 10px',
                    fontSize: '15px',
                    fontWeight: 800,
                  }}
                >
                  阶段二
                </span>
                <span style={{ fontSize: '20px', fontWeight: 800, color: theme.colors.emerald }}>
                  多路平衡归并 (Multi-way Balanced Merge)
                </span>
              </div>
              <span
                style={{
                  fontSize: '14px',
                  color: theme.colors.emerald,
                  background: 'rgba(16,185,129,0.15)',
                  padding: '4px 10px',
                  borderRadius: '6px',
                  fontFamily: theme.fonts.mono,
                  fontWeight: 700,
                }}
              >
                每趟 I/O 开销：2N 次 (全卷读写)
              </span>
            </div>

            {/* 归并树示意图 (层层合并) */}
            <div
              style={{
                background: 'rgba(2, 6, 23, 0.6)',
                borderRadius: '14px',
                padding: '16px 20px',
                border: '1px solid rgba(255,255,255,0.06)',
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                gap: '12px',
              }}
            >
              {/* 树顶 (最终大段) */}
              <div
                style={{
                  width: '280px',
                  height: '42px',
                  background:
                    mergeProgress >= 0.8
                      ? 'linear-gradient(135deg, rgba(16,185,129,0.4), rgba(5,150,105,0.3))'
                      : 'rgba(30, 41, 59, 0.4)',
                  border:
                    mergeProgress >= 0.8 ? '2px solid #34d399' : '1px dashed rgba(255,255,255,0.2)',
                  borderRadius: '10px',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  color: '#fff',
                  fontSize: '15px',
                  fontWeight: 800,
                  boxShadow: mergeProgress >= 0.8 ? theme.shadows.glowEmerald : 'none',
                }}
              >
                最终完全有序大文件 (1个大段)
              </div>

              <div style={{ color: theme.colors.cyan, fontSize: '16px' }}>⬆️ 经过 S 趟归并 ⬆️</div>

              {/* 中间层 (2路归并) */}
              <div style={{ display: 'flex', gap: '30px', width: '100%', justifyContent: 'center' }}>
                <div
                  style={{
                    width: '180px',
                    height: '38px',
                    background:
                      mergeProgress >= 0.4 ? 'rgba(56, 189, 248, 0.25)' : 'rgba(30, 41, 59, 0.4)',
                    border: '1px solid #38bdf8',
                    borderRadius: '8px',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    color: '#fff',
                    fontSize: '13px',
                    fontWeight: 700,
                  }}
                >
                  第 1 趟归并生成段 1
                </div>
                <div
                  style={{
                    width: '180px',
                    height: '38px',
                    background:
                      mergeProgress >= 0.4 ? 'rgba(56, 189, 248, 0.25)' : 'rgba(30, 41, 59, 0.4)',
                    border: '1px solid #38bdf8',
                    borderRadius: '8px',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    color: '#fff',
                    fontSize: '13px',
                    fontWeight: 700,
                  }}
                >
                  第 1 趟归并生成段 2
                </div>
              </div>

              {/* 底层 初始段 */}
              <div style={{ display: 'flex', gap: '16px', width: '100%', justifyContent: 'center' }}>
                {['初始段 1', '初始段 2', '初始段 3', '初始段 4'].map((name, i) => (
                  <div
                    key={i}
                    style={{
                      width: '105px',
                      height: '34px',
                      background: 'rgba(51, 65, 85, 0.5)',
                      border: '1px solid rgba(255,255,255,0.15)',
                      borderRadius: '6px',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      color: theme.colors.textSecondary,
                      fontSize: '12px',
                    }}
                  >
                    {name}
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>

        {/* 右侧：考研必背总公式卡片与优化破局 */}
        <div
          style={{
            display: 'flex',
            flexDirection: 'column',
            gap: '20px',
            transform: `translateY(${interpolate(formulaSpring, [0, 1], [30, 0])}px)`,
            opacity: formulaSpring,
          }}
        >
          {/* 公式卡片 1 */}
          <FormulaBox
            title="归并趟数 S 理论公式"
            formula="S = ⌈ log_k r ⌉"
            explanation="k 为归并路数，r 为初始归并段数。向上取整表示最后一趟即使没填满也算完整一趟！"
            badge="考点核心"
            accentColor={theme.colors.cyan}
          />

          {/* 公式卡片 2 */}
          <FormulaBox
            title="外部排序总 I/O 读写次数"
            formula="总 I/O = 2N + 2N · ⌈ log_k r ⌉ = 2N(1 + S)"
            explanation="N 为外存总块数。2N 来自生成初始段的 1 读 1 写；后续每一趟归并都要把全卷数据再读入写回 2N 次！"
            badge="大题必背"
            accentColor={theme.colors.amber}
          />

          {/* 破局指引 */}
          <div
            style={{
              background: 'linear-gradient(135deg, rgba(30, 41, 59, 0.7), rgba(15, 23, 42, 0.9))',
              border: '1px solid rgba(168, 85, 247, 0.35)',
              borderRadius: '16px',
              padding: '18px 22px',
            }}
          >
            <div
              style={{
                fontSize: '16px',
                fontWeight: 800,
                color: theme.colors.purple,
                marginBottom: '8px',
                display: 'flex',
                alignItems: 'center',
                gap: '8px',
              }}
            >
              <span>🚀</span>
              <span>如何减少总 I/O？考研三大神兵利器</span>
            </div>
            <ul
              style={{
                margin: 0,
                paddingLeft: '20px',
                fontSize: '14px',
                color: theme.colors.textSecondary,
                lineHeight: 1.6,
              }}
            >
              <li>
                <strong style={{ color: theme.colors.cyan }}>增大路数 k</strong>：趟数 S
                剧减！但内部比较变慢 → 引入【<strong>败者树</strong>】
              </li>
              <li>
                <strong style={{ color: theme.colors.emerald }}>减少初始段数 r</strong>：让段更长
                → 引入【<strong>置换-选择排序</strong>】
              </li>
              <li>
                <strong style={{ color: theme.colors.amber }}>段长不相等时</strong>：如何最省 I/O
                → 引入【<strong>最佳归并树</strong>】
              </li>
            </ul>
          </div>
        </div>
      </div>

      {/* 底部动态字幕 */}
      {frame < 260 && (
        <Subtitle
          text="外部排序分为两步：第一步切成 r 个初始有序段，第二步进行 k 路归并层层合并！"
          highlightWords={['两步', '初始有序段', 'k 路归并']}
          teacherTip="两阶段通识"
          startFrame={0}
          durationFrames={260}
        />
      )}
      {frame >= 260 && frame < 520 && (
        <Subtitle
          text="归并趟数等于 ⌈log_k r⌉！每趟都要读写全部 N 块数据，所以每趟产生 2N 次 I/O！"
          highlightWords={['⌈log_k r⌉', '每趟产生 2N 次 I/O', '全部 N 块']}
          teacherTip="大题公式拆解"
          startFrame={260}
          durationFrames={260}
        />
      )}
      {frame >= 520 && (
        <Subtitle
          text="总 I/O 就是 2N(1 + S)！要省 I/O，要么增大 k，要么减少 r，由此诞生三大神器！"
          highlightWords={['2N(1 + S)', '增大 k', '减少 r', '三大神器']}
          teacherTip="核心破局脉络"
          startFrame={520}
          durationFrames={380}
        />
      )}
    </div>
  );
};
