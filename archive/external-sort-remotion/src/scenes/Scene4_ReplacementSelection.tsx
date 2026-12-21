import React from 'react';
import { interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { Background } from '../components/Background';
import { Header } from '../components/Header';
import { Subtitle } from '../components/Subtitle';
import { FormulaBox } from '../components/FormulaBox';
import { theme } from '../styles/theme';

export const Scene4_ReplacementSelection: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  // 动画时间轴节点：
  // 0~200: 介绍为什么传统内排段长只能为 w
  // 200~500: 展示工作区内存，输出最小者并补位
  // 500~800: 演示“新元素小于刚输出者 -> 触发冻结变灰”
  // 800~1080: 全部冻结 -> 开启下一段，揭晓 2w 奇迹

  // 槽位状态演变
  // 槽位 1: 初始 6 -> 输出后补入 15 (不冻结) -> 输出后补入 2 (冻结!)
  const isStep2 = frame > 300;
  const isStep3 = frame > 600;

  const slot1Val = isStep3 ? 2 : isStep2 ? 15 : 6;
  const slot1Frozen = isStep3;

  const slot2Val = 12;
  const slot3Val = 17;
  const slot4Val = 24;

  // 已输出的 Run 1 序列
  const run1List = [];
  if (frame > 250) run1List.push(6);
  if (frame > 500) run1List.push(12);
  if (frame > 750) run1List.push(15);
  if (frame > 900) run1List.push(17);
  if (frame > 1000) run1List.push(24);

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
        sceneNum="04"
        title="神兵利器二：置换-选择排序 (突破内存容量天花板)"
        subtitle="如何用仅容纳 w 个记录的内存，切出平均长度达 2w 的超长归并段？"
      />

      <div
        style={{
          position: 'absolute',
          top: '125px',
          left: '60px',
          right: '60px',
          bottom: '120px',
          display: 'grid',
          gridTemplateColumns: '1.2fr 0.8fr',
          gap: '36px',
        }}
      >
        {/* 左侧：动态流水线与工作区 */}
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
          {/* 输入流与输出流全景 */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
            {/* 待输入的外部流 */}
            <div
              style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                background: 'rgba(30, 41, 59, 0.5)',
                borderRadius: '12px',
                padding: '10px 16px',
                border: '1px solid rgba(255,255,255,0.08)',
              }}
            >
              <span style={{ fontSize: '14px', color: theme.colors.cyan, fontWeight: 700 }}>
                📥 外存输入流 (陆续读入):
              </span>
              <div style={{ display: 'flex', gap: '8px', fontFamily: theme.fonts.mono }}>
                {['15', '2', '8', '22', '35', '...'].map((num, i) => (
                  <span
                    key={i}
                    style={{
                      background: i === 0 && !isStep2 ? '#0284c7' : i === 1 && isStep2 && !isStep3 ? '#f43f5e' : 'rgba(51, 65, 85, 0.6)',
                      color: '#fff',
                      padding: '2px 8px',
                      borderRadius: '6px',
                      fontSize: '13px',
                      fontWeight: 700,
                    }}
                  >
                    {num}
                  </span>
                ))}
              </div>
            </div>

            {/* 核心工作区内存 (容量 w = 4) */}
            <div
              style={{
                background: 'rgba(15, 118, 110, 0.2)',
                border: '2px solid #14b8a6',
                borderRadius: '18px',
                padding: '18px 20px',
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
                <span style={{ fontSize: '17px', fontWeight: 800, color: '#2dd4bf' }}>
                  🧠 内存工作区 (容量 w = 4 个记录)
                </span>
                <span
                  style={{
                    fontSize: '12px',
                    color: isStep3 ? theme.colors.rose : theme.colors.emerald,
                    background: isStep3 ? 'rgba(244,63,94,0.15)' : 'rgba(16,185,129,0.15)',
                    padding: '3px 10px',
                    borderRadius: '6px',
                    fontWeight: 700,
                  }}
                >
                  {isStep3 ? '⚠️ 出现比上一输出小的元素 -> 冻结！' : '运行状态：正常输出中'}
                </span>
              </div>

              {/* 4 个槽位 */}
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '14px' }}>
                {/* 槽位 1 */}
                <div
                  style={{
                    height: '80px',
                    background: slot1Frozen
                      ? 'rgba(51, 65, 85, 0.8)'
                      : isStep2
                      ? 'rgba(14, 165, 233, 0.25)'
                      : 'rgba(245, 158, 11, 0.25)',
                    border: slot1Frozen
                      ? '2px dashed #94a3b8'
                      : isStep2
                      ? '2px solid #38bdf8'
                      : '2px solid #fbbf24',
                    borderRadius: '12px',
                    display: 'flex',
                    flexDirection: 'column',
                    alignItems: 'center',
                    justifyContent: 'center',
                    position: 'relative',
                    fontFamily: theme.fonts.mono,
                  }}
                >
                  <span style={{ fontSize: '11px', color: slot1Frozen ? '#94a3b8' : theme.colors.cyan }}>
                    槽位 1
                  </span>
                  <span style={{ fontSize: '26px', fontWeight: 800, color: slot1Frozen ? '#94a3b8' : '#fff' }}>
                    {slot1Val}
                  </span>
                  {slot1Frozen && (
                    <span
                      style={{
                        position: 'absolute',
                        bottom: '4px',
                        fontSize: '10px',
                        background: '#ef4444',
                        color: '#fff',
                        padding: '1px 5px',
                        borderRadius: '4px',
                        fontWeight: 800,
                      }}
                    >
                      ❄️ 冻结(下段用)
                    </span>
                  )}
                </div>

                {/* 槽位 2 */}
                <div
                  style={{
                    height: '80px',
                    background: frame > 500 && frame < 750 ? 'rgba(245, 158, 11, 0.25)' : 'rgba(30, 41, 59, 0.6)',
                    border: frame > 500 && frame < 750 ? '2px solid #fbbf24' : '1px solid rgba(255,255,255,0.15)',
                    borderRadius: '12px',
                    display: 'flex',
                    flexDirection: 'column',
                    alignItems: 'center',
                    justifyContent: 'center',
                    fontFamily: theme.fonts.mono,
                  }}
                >
                  <span style={{ fontSize: '11px', color: theme.colors.cyan }}>槽位 2</span>
                  <span style={{ fontSize: '26px', fontWeight: 800, color: '#fff' }}>{slot2Val}</span>
                </div>

                {/* 槽位 3 */}
                <div
                  style={{
                    height: '80px',
                    background: 'rgba(30, 41, 59, 0.6)',
                    border: '1px solid rgba(255,255,255,0.15)',
                    borderRadius: '12px',
                    display: 'flex',
                    flexDirection: 'column',
                    alignItems: 'center',
                    justifyContent: 'center',
                    fontFamily: theme.fonts.mono,
                  }}
                >
                  <span style={{ fontSize: '11px', color: theme.colors.cyan }}>槽位 3</span>
                  <span style={{ fontSize: '26px', fontWeight: 800, color: '#fff' }}>{slot3Val}</span>
                </div>

                {/* 槽位 4 */}
                <div
                  style={{
                    height: '80px',
                    background: 'rgba(30, 41, 59, 0.6)',
                    border: '1px solid rgba(255,255,255,0.15)',
                    borderRadius: '12px',
                    display: 'flex',
                    flexDirection: 'column',
                    alignItems: 'center',
                    justifyContent: 'center',
                    fontFamily: theme.fonts.mono,
                  }}
                >
                  <span style={{ fontSize: '11px', color: theme.colors.cyan }}>槽位 4</span>
                  <span style={{ fontSize: '26px', fontWeight: 800, color: '#fff' }}>{slot4Val}</span>
                </div>
              </div>
            </div>

            {/* 输出归并段 Run 1 持续增长 */}
            <div
              style={{
                background: 'rgba(30, 41, 59, 0.6)',
                borderRadius: '14px',
                padding: '14px 18px',
                border: '1px solid rgba(16,185,129,0.3)',
              }}
            >
              <div
                style={{
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  marginBottom: '10px',
                }}
              >
                <span style={{ fontSize: '15px', color: theme.colors.emerald, fontWeight: 800 }}>
                  📤 正在生成的初始段 [Run 1] (单调递增):
                </span>
                <span style={{ fontSize: '13px', color: theme.colors.amber, fontWeight: 700 }}>
                  当前已收录：{run1List.length} 个元素 (突破 w=4 的限制!)
                </span>
              </div>
              <div
                style={{
                  display: 'flex',
                  gap: '8px',
                  minHeight: '36px',
                  alignItems: 'center',
                  fontFamily: theme.fonts.mono,
                }}
              >
                {run1List.length === 0 ? (
                  <span style={{ fontSize: '13px', color: theme.colors.textMuted }}>等待输出...</span>
                ) : (
                  run1List.map((val, idx) => (
                    <span
                      key={idx}
                      style={{
                        background: 'rgba(16, 185, 129, 0.3)',
                        border: '1px solid #34d399',
                        color: '#fff',
                        padding: '4px 12px',
                        borderRadius: '6px',
                        fontSize: '15px',
                        fontWeight: 800,
                      }}
                    >
                      {val}
                    </span>
                  ))
                )}
                <span style={{ fontSize: '14px', color: theme.colors.emerald }}>...不断延长 ➡️</span>
              </div>
            </div>
          </div>

          {/* 底部解冻与阶段判断 */}
          <div
            style={{
              background: 'rgba(2, 6, 23, 0.7)',
              borderRadius: '12px',
              padding: '12px 18px',
              fontSize: '14px',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
            }}
          >
            <span style={{ color: theme.colors.cyan }}>
              {isStep3
                ? '❄️ 2 < 12 破坏递增性，立即冻结！待工作区全部冻结后，解冻并开启 Run 2！'
                : '🚀 15 ≥ 6 符合递增，直接留在活跃工作区，Run 1 长度持续增加！'}
            </span>
          </div>
        </div>

        {/* 右侧：算法四步法与考研考点卡片 */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
          {/* 算法四步法 */}
          <div
            style={{
              background: 'rgba(15, 23, 42, 0.85)',
              border: '1px solid rgba(56, 189, 248, 0.3)',
              borderRadius: '20px',
              padding: '22px 26px',
              boxShadow: '0 10px 30px rgba(0,0,0,0.4)',
            }}
          >
            <div style={{ fontSize: '18px', fontWeight: 800, color: '#fff', marginBottom: '12px' }}>
              ⚙️ 置换-选择排序算法四步法
            </div>
            <ol
              style={{
                margin: 0,
                paddingLeft: '20px',
                fontSize: '13.5px',
                color: theme.colors.textSecondary,
                lineHeight: 1.7,
              }}
            >
              <li>
                选出工作区中所有<strong style={{ color: theme.colors.cyan }}>未冻结</strong>的最小值 MIN 输出
              </li>
              <li>立即从外存读入新记录填补空位</li>
              <li>
                若新记录 <strong style={{ color: theme.colors.emerald }}>≥ MIN</strong>，保持活跃；若{' '}
                <strong style={{ color: theme.colors.rose }}>&lt; MIN</strong>，打上
                <strong style={{ color: theme.colors.rose }}>【冻结】</strong>标记
              </li>
              <li>
                当工作区<strong style={{ color: theme.colors.amber }}>全部冻结</strong>
                时，当前段结束！<strong style={{ color: '#fff' }}>全部解冻</strong>，开启下一个段！
              </li>
            </ol>
          </div>

          {/* 考研公式卡片 */}
          <FormulaBox
            title="初始归并段长度理论极限"
            formula="平均段长 L_avg ≈ 2w"
            explanation="w 为内存工作区容量。在数据完全随机分布的数学期望下，生成的归并段平均长度约为工作区大小的 2 倍！"
            badge="考点核心"
            accentColor={theme.colors.emerald}
          />

          {/* 考场提分点拨 */}
          <div
            style={{
              background: 'linear-gradient(135deg, rgba(245,158,11,0.15), rgba(15,23,42,0.9))',
              border: '1px solid rgba(251,191,36,0.3)',
              borderRadius: '16px',
              padding: '16px 20px',
            }}
          >
            <div style={{ fontSize: '15px', fontWeight: 800, color: theme.colors.amber, marginBottom: '6px' }}>
              💡 考研为什么爱考置换-选择排序？
            </div>
            <p style={{ fontSize: '13px', color: theme.colors.textSecondary, margin: 0, lineHeight: 1.5 }}>
              段长翻倍 → 初始段数 r 直接减半 → 归并趟数 S = ⌈log_k r⌉ 减少！
              但它留下了新问题：<strong>生成的各个归并段长短不一，该怎么合并？</strong>
            </p>
          </div>
        </div>
      </div>

      {/* 底部字幕 */}
      {frame < 320 && (
        <Subtitle
          text="传统内排受限于内存大小 w，切出的初始段长度只能是 w，段数 r 很大！"
          highlightWords={['受限于内存大小 w', '段数 r 很大']}
          teacherTip="痛点唤醒"
          startFrame={0}
          durationFrames={320}
        />
      )}
      {frame >= 320 && frame < 720 && (
        <Subtitle
          text="置换选择排序：输出当前最小，读入新数。新数只要 ≥ 刚输出的数，就能接着编入当前段！"
          highlightWords={['置换选择排序', '新数只要 ≥ 刚输出的数', '接着编入当前段']}
          teacherTip="算法精髓"
          startFrame={320}
          durationFrames={400}
        />
      )}
      {frame >= 720 && (
        <Subtitle
          text="新数比刚才小的被打上冻结！全部冻结后开启下一段。平均段长直接飙升到 2w！"
          highlightWords={['打上冻结', '全部冻结后开启下一段', '平均段长直接飙升到 2w']}
          teacherTip="考研必杀结论"
          startFrame={720}
          durationFrames={360}
        />
      )}
    </div>
  );
};
