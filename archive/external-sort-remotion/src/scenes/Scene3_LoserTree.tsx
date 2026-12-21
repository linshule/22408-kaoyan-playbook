import React from 'react';
import { interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { Background } from '../components/Background';
import { Header } from '../components/Header';
import { Subtitle } from '../components/Subtitle';
import { FormulaBox } from '../components/FormulaBox';
import { theme } from '../styles/theme';

export const Scene3_LoserTree: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  // 动画阶段：
  // 0~200: 介绍为什么需要败者树（k-1 次比较的痛点）
  // 200~600: 败者树结构展示（败者留原地，胜者往上走）
  // 600~1080: 动态更新比武动画（冠军9出列，新元素25进场重构）

  const showTree = frame > 120;
  const treeSpring = spring({ frame: frame - 120, fps, config: { damping: 14 } });
  
  // 动态更新模拟时间点
  const isReplacing = frame > 550;
  const replaceProgress = interpolate(frame, [550, 680], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  // 段1新进元素：从 9 变为 25
  const seg1Val = isReplacing ? 25 : 9;
  // 最终新冠军：初始是 9，重构后是 12
  const championVal = frame > 720 ? 12 : (isReplacing ? '比武中...' : 9);
  const championColor = frame > 720 ? theme.colors.emerald : theme.colors.amber;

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
        sceneNum="03"
        title="神兵利器一：败者树 (Loser Tree) 内部比较大提速"
        subtitle="为什么叫败者树？每次选出最小元素为何只需 ⌈log₂ k⌉ 次比较？"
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
        {/* 左侧：败者树结构与动态比武模拟 */}
        <div
          style={{
            background: 'rgba(15, 23, 42, 0.85)',
            border: '1px solid rgba(56, 189, 248, 0.3)',
            borderRadius: '24px',
            padding: '24px 30px',
            boxShadow: '0 15px 35px rgba(0,0,0,0.5)',
            display: 'flex',
            flexDirection: 'column',
            justifyContent: 'space-between',
            position: 'relative',
            opacity: showTree ? treeSpring : 0.2,
            transform: `scale(${showTree ? treeSpring : 0.95})`,
          }}
        >
          {/* 顶部标题与口诀 */}
          <div
            style={{
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
              borderBottom: '1px solid rgba(255,255,255,0.08)',
              paddingBottom: '12px',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
              <span style={{ fontSize: '20px', fontWeight: 800, color: theme.colors.cyan }}>
                🌲 4 路归并败者树结构图 (k = 4)
              </span>
            </div>
            <div
              style={{
                fontSize: '13px',
                color: theme.colors.emerald,
                background: 'rgba(16,185,129,0.15)',
                border: '1px solid rgba(16,185,129,0.3)',
                padding: '4px 12px',
                borderRadius: '8px',
                fontWeight: 700,
              }}
            >
              🔑 核心法则：败者留原地，胜者往上走
            </div>
          </div>

          {/* 败者树可视化画布 (SVG 连接线 + HTML 节点) */}
          <div
            style={{
              position: 'relative',
              height: '380px',
              display: 'flex',
              flexDirection: 'column',
              justifyContent: 'space-around',
              alignItems: 'center',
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
              {/* 树顶 ls[0] 到内部 ls[1] */}
              <line x1="50%" y1="62" x2="50%" y2="105" stroke="rgba(251, 191, 36, 0.5)" strokeWidth="2" strokeDasharray="4 2" />
              
              {/* ls[1] 到 ls[2] 和 ls[3] */}
              <line x1="50%" y1="145" x2="34%" y2="190" stroke="rgba(244, 63, 94, 0.45)" strokeWidth="2" />
              <line x1="50%" y1="145" x2="66%" y2="190" stroke="rgba(244, 63, 94, 0.45)" strokeWidth="2" />

              {/* ls[2] 到 叶子段0 和 叶子段1 */}
              <line x1="34%" y1="228" x2="22%" y2="280" stroke="rgba(56, 189, 248, 0.4)" strokeWidth="2" />
              <line x1="34%" y1="228" x2="40%" y2="280" stroke="rgba(56, 189, 248, 0.4)" strokeWidth="2" />

              {/* ls[3] 到 叶子段2 和 叶子段3 */}
              <line x1="66%" y1="228" x2="60%" y2="280" stroke="rgba(56, 189, 248, 0.4)" strokeWidth="2" />
              <line x1="66%" y1="228" x2="78%" y2="280" stroke="rgba(56, 189, 248, 0.4)" strokeWidth="2" />
            </svg>
            {/* Level 0: 树顶总冠军 ls[0] */}
            <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '4px' }}>
              <span style={{ fontSize: '12px', color: theme.colors.amber, fontWeight: 700 }}>
                树顶 ls[0] (总冠军·全局最小)
              </span>
              <div
                style={{
                  width: '90px',
                  height: '48px',
                  background:
                    frame > 720
                      ? 'linear-gradient(135deg, rgba(16,185,129,0.4), rgba(5,150,105,0.4))'
                      : 'linear-gradient(135deg, rgba(245,158,11,0.4), rgba(217,119,6,0.3))',
                  border: `2px solid ${championColor}`,
                  borderRadius: '12px',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  fontSize: '22px',
                  fontWeight: 900,
                  color: championColor,
                  boxShadow:
                    frame > 720 ? theme.shadows.glowEmerald : theme.shadows.glowAmber,
                  fontFamily: theme.fonts.mono,
                }}
              >
                {championVal}
              </div>
            </div>

            {/* Level 1: 根内部结点 ls[1] */}
            <div style={{ display: 'flex', justifyContent: 'center' }}>
              <div
                style={{
                  width: '160px',
                  height: '42px',
                  background: 'rgba(244, 63, 94, 0.2)',
                  border: '1px solid #fb7185',
                  borderRadius: '10px',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  fontSize: '14px',
                  color: '#fecdd3',
                  fontWeight: 700,
                  boxShadow: isReplacing && frame > 680 ? theme.shadows.glowRose : 'none',
                }}
              >
                内部 ls[1] (败者: {frame > 700 ? '段0 [17]' : '段2 [12]'})
              </div>
            </div>

            {/* Level 2: 内部结点 ls[2], ls[3] */}
            <div style={{ display: 'flex', gap: '140px', justifyContent: 'center' }}>
              <div
                style={{
                  width: '150px',
                  height: '38px',
                  background: 'rgba(244, 63, 94, 0.2)',
                  border: '1px solid #fb7185',
                  borderRadius: '8px',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  fontSize: '13px',
                  color: '#fecdd3',
                  fontWeight: 700,
                  boxShadow: isReplacing && frame > 600 && frame <= 680 ? theme.shadows.glowRose : 'none',
                }}
              >
                ls[2] (败者: {isReplacing && frame > 620 ? '段1 [25]' : '段0 [17]'})
              </div>
              <div
                style={{
                  width: '150px',
                  height: '38px',
                  background: 'rgba(244, 63, 94, 0.2)',
                  border: '1px solid #fb7185',
                  borderRadius: '8px',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  fontSize: '13px',
                  color: '#fecdd3',
                  fontWeight: 700,
                }}
              >
                ls[3] (败者: 段3 [20])
              </div>
            </div>

            {/* Level 3: 4个叶子结点 (4路归并段当前读入值) */}
            <div style={{ display: 'flex', gap: '20px', justifyContent: 'center' }}>
              {[
                { seg: '段 0', val: 17, state: 'normal' },
                { seg: '段 1', val: seg1Val, state: isReplacing ? 'highlight' : 'winner' },
                { seg: '段 2', val: 12, state: frame > 720 ? 'winner' : 'normal' },
                { seg: '段 3', val: 20, state: 'normal' },
              ].map((item, idx) => (
                <div
                  key={idx}
                  style={{
                    width: '96px',
                    height: '62px',
                    background:
                      item.state === 'winner'
                        ? 'rgba(16, 185, 129, 0.3)'
                        : item.state === 'highlight'
                        ? 'rgba(251, 191, 36, 0.35)'
                        : 'rgba(30, 41, 59, 0.7)',
                    border:
                      item.state === 'winner'
                        ? '2px solid #34d399'
                        : item.state === 'highlight'
                        ? '2px solid #fbbf24'
                        : '1px solid rgba(255,255,255,0.15)',
                    borderRadius: '12px',
                    display: 'flex',
                    flexDirection: 'column',
                    alignItems: 'center',
                    justifyContent: 'center',
                    fontFamily: theme.fonts.mono,
                  }}
                >
                  <span style={{ fontSize: '11px', color: theme.colors.cyan, fontWeight: 700 }}>
                    {item.seg}
                  </span>
                  <span style={{ fontSize: '22px', fontWeight: 800, color: '#fff' }}>
                    {item.val}
                  </span>
                </div>
              ))}
            </div>
          </div>

          {/* 动态比武状态条 */}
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
              {isReplacing
                ? '⚡ 动态重构：新元素 25 入场，沿树向上进行 ⌈log₂ 4⌉ = 2 次比较！'
                : '✅ 初始状态：段1的【9】胜出荣膺总冠军！准备输出到外存...'}
            </span>
            <span
              style={{
                color: theme.colors.amber,
                fontFamily: theme.fonts.mono,
                fontWeight: 700,
              }}
            >
              本次比较次数：2 次
            </span>
          </div>
        </div>

        {/* 右侧：性能质变对比与考点公式卡片 */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '22px' }}>
          {/* 对比卡片 */}
          <div
            style={{
              background: 'rgba(15, 23, 42, 0.85)',
              border: '1px solid rgba(16, 185, 129, 0.35)',
              borderRadius: '20px',
              padding: '24px 28px',
              boxShadow: '0 10px 30px rgba(0,0,0,0.4)',
            }}
          >
            <div style={{ fontSize: '19px', fontWeight: 800, color: '#fff', marginBottom: '14px' }}>
              📊 内部比较次数断崖式下跌
            </div>
            <div style={{ display: 'flex', gap: '14px', marginBottom: '14px' }}>
              <div
                style={{
                  flex: 1,
                  background: 'rgba(244,63,94,0.15)',
                  border: '1px solid rgba(244,63,94,0.4)',
                  borderRadius: '12px',
                  padding: '14px',
                  textAlign: 'center',
                }}
              >
                <div style={{ fontSize: '13px', color: '#fecdd3', fontWeight: 700 }}>传统线性比较</div>
                <div style={{ fontSize: '26px', fontWeight: 900, color: theme.colors.rose, margin: '4px 0' }}>
                  k - 1 次
                </div>
                <div style={{ fontSize: '12px', color: theme.colors.textMuted }}>k=16 时需比 15 次</div>
              </div>
              <div
                style={{
                  flex: 1,
                  background: 'rgba(16,185,129,0.15)',
                  border: '1px solid rgba(16,185,129,0.4)',
                  borderRadius: '12px',
                  padding: '14px',
                  textAlign: 'center',
                }}
              >
                <div style={{ fontSize: '13px', color: '#a7f3d0', fontWeight: 700 }}>败者树单路比武</div>
                <div style={{ fontSize: '26px', fontWeight: 900, color: theme.colors.emerald, margin: '4px 0' }}>
                  ⌈ log₂ k ⌉ 次
                </div>
                <div style={{ fontSize: '12px', color: theme.colors.textMuted }}>k=16 时只需 4 次！</div>
              </div>
            </div>
            <p style={{ fontSize: '14px', color: theme.colors.textSecondary, margin: 0, lineHeight: 1.5 }}>
              有了败者树，<strong>大幅增大归并路数 k 不再导致内部比较瘫痪</strong>！
            </p>
          </div>

          {/* 公式卡片 */}
          <FormulaBox
            title="败者树内部比较开销"
            formula="单次选出最小: ⌈ log_2 k ⌉ 次"
            explanation="树高为 ⌈log₂ k⌉ + 1。每次只需从叶子节点一路向上与父结点的败者比一次，因此与 k 的线性规模脱钩！"
            badge="考点必考"
            accentColor={theme.colors.emerald}
          />

          {/* 避坑口诀 */}
          <div
            style={{
              background: 'linear-gradient(135deg, rgba(2,132,199,0.2), rgba(15,23,42,0.9))',
              border: '1px solid rgba(56,189,248,0.3)',
              borderRadius: '16px',
              padding: '16px 20px',
            }}
          >
            <div style={{ fontSize: '15px', fontWeight: 800, color: theme.colors.cyan, marginBottom: '6px' }}>
              💡 为什么叫败者树而不是胜者树？
            </div>
            <p style={{ fontSize: '13px', color: theme.colors.textSecondary, margin: 0, lineHeight: 1.5 }}>
              胜者树的父结点存的是胜者，新元素向上比武时，需要去查兄弟结点是谁（必须多读一个指针）；而<strong>败者树父结点存的就是待交手的败者，直接比，代码极简极快</strong>！
            </p>
          </div>
        </div>
      </div>

      {/* 底部字幕 */}
      {frame < 300 && (
        <Subtitle
          text="多路归并时，如果路数 k 很大，每次选最小值要比较 k-1 次，内部比较会拖死 CPU！"
          highlightWords={['路数 k 很大', 'k-1 次', '拖死 CPU']}
          teacherTip="痛点唤醒"
          startFrame={0}
          durationFrames={300}
        />
      )}
      {frame >= 300 && frame < 650 && (
        <Subtitle
          text="败者树的绝妙哲学：输了的当败者留原地，胜者继续往上走，树顶 ls[0] 坐镇总冠军！"
          highlightWords={['败者留原地', '胜者往上走', '总冠军']}
          teacherTip="结构精髓"
          startFrame={300}
          durationFrames={350}
        />
      )}
      {frame >= 650 && (
        <Subtitle
          text="冠军输出后新元素补位，只需单路向上比 ⌈log₂ k⌉ 次！k=16 时从 15 次骤降到 4 次！"
          highlightWords={['⌈log₂ k⌉ 次', '15 次骤降到 4 次', '性能飞跃']}
          teacherTip="秒杀结论"
          startFrame={650}
          durationFrames={430}
        />
      )}
    </div>
  );
};
