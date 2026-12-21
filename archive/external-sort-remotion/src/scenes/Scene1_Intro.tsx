import React from 'react';
import { interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { Background } from '../components/Background';
import { Header } from '../components/Header';
import { Subtitle } from '../components/Subtitle';
import { theme } from '../styles/theme';

export const Scene1_Intro: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  // 动画弹簧
  const springDisk = spring({ frame: frame - 15, fps, config: { damping: 14 } });
  const springMem = spring({ frame: frame - 35, fps, config: { damping: 14 } });
  const springCard = spring({ frame: frame - 70, fps, config: { damping: 14 } });

  // 磁盘数据块位移向内存动画 (在 180~360 帧之间触发模拟读入)
  const transferProgress = interpolate(frame, [180, 240], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const transferX = interpolate(transferProgress, [0, 1], [0, 360]);
  const transferOpacity = interpolate(transferProgress, [0, 0.2, 0.8, 1], [0, 1, 1, 0.2]);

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
        sceneNum="01"
        title="外部排序的产生与核心矛盾"
        subtitle="为什么需要外部排序？衡量快慢的唯一物理黄金准绳是什么？"
      />

      {/* 主展示区 */}
      <div
        style={{
          position: 'absolute',
          top: '140px',
          left: '64px',
          right: '64px',
          bottom: '120px',
          display: 'grid',
          gridTemplateColumns: '1fr 1fr',
          gap: '40px',
          alignItems: 'center',
        }}
      >
        {/* 左侧：物理空间冲突动画 (磁盘 vs 内存) */}
        <div
          style={{
            background: 'rgba(15, 23, 42, 0.75)',
            border: '1px solid rgba(56, 189, 248, 0.25)',
            borderRadius: '24px',
            padding: '36px',
            boxShadow: '0 20px 40px rgba(0,0,0,0.5)',
            display: 'flex',
            flexDirection: 'column',
            gap: '28px',
            position: 'relative',
          }}
        >
          <div
            style={{
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
              borderBottom: '1px solid rgba(255,255,255,0.1)',
              paddingBottom: '14px',
            }}
          >
            <span style={{ fontSize: '24px', fontWeight: 800, color: theme.colors.cyan }}>
              💾 计算机存储层级巨大鸿沟
            </span>
            <span
              style={{
                fontSize: '14px',
                color: theme.colors.rose,
                background: 'rgba(244,63,94,0.15)',
                padding: '4px 10px',
                borderRadius: '6px',
                fontWeight: 700,
              }}
            >
              速度相差 100,000+ 倍
            </span>
          </div>

          {/* 外存 磁盘 */}
          <div
            style={{
              transform: `scale(${springDisk})`,
              opacity: springDisk,
              background: 'rgba(30, 41, 59, 0.7)',
              borderRadius: '16px',
              padding: '20px',
              border: '1px solid rgba(148, 163, 184, 0.2)',
            }}
          >
            <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '12px' }}>
              <span style={{ fontSize: '18px', fontWeight: 700, color: theme.colors.textPrimary }}>
                💽 外存磁盘 (容量超大 · 机械/固态寻道极慢)
              </span>
              <span style={{ fontSize: '16px', color: theme.colors.amber, fontWeight: 700 }}>
                待排数据：16 GB
              </span>
            </div>
            {/* 磁盘多数据块展示 */}
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px' }}>
              {Array.from({ length: 16 }).map((_, idx) => (
                <div
                  key={idx}
                  style={{
                    width: '42px',
                    height: '42px',
                    background:
                      idx < 2 && frame > 180
                        ? 'rgba(56, 189, 248, 0.4)'
                        : 'rgba(51, 65, 85, 0.8)',
                    border:
                      idx < 2 && frame > 180
                        ? '2px solid #38bdf8'
                        : '1px solid rgba(255,255,255,0.1)',
                    borderRadius: '8px',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    fontSize: '13px',
                    color: '#fff',
                    fontWeight: 700,
                    fontFamily: theme.fonts.mono,
                  }}
                >
                  B{idx + 1}
                </div>
              ))}
            </div>
          </div>

          {/* 搬运箭头与流动数据块 */}
          <div
            style={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              gap: '16px',
              color: theme.colors.cyan,
              fontSize: '16px',
              fontWeight: 700,
            }}
          >
            <span>⬇️ 每次只能按【数据块 (Block/Page)】分批搬运进内存 I/O</span>
            {frame > 180 && frame < 360 && (
              <div
                style={{
                  position: 'absolute',
                  top: '170px',
                  left: `${200 + transferX * 0.3}px`,
                  opacity: transferOpacity,
                  background: '#38bdf8',
                  color: '#080d1a',
                  padding: '4px 10px',
                  borderRadius: '6px',
                  fontWeight: 800,
                  fontSize: '13px',
                  boxShadow: theme.shadows.glowCyan,
                }}
              >
                块 I/O 搬运中...
              </div>
            )}
          </div>

          {/* 内存 工作区 */}
          <div
            style={{
              transform: `scale(${springMem})`,
              opacity: springMem,
              background: 'rgba(15, 118, 110, 0.25)',
              borderRadius: '16px',
              padding: '20px',
              border: '2px dashed #14b8a6',
            }}
          >
            <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '12px' }}>
              <span style={{ fontSize: '18px', fontWeight: 700, color: '#2dd4bf' }}>
                🧠 内部内存缓冲区 (速度极快 · 容量极小)
              </span>
              <span style={{ fontSize: '16px', color: theme.colors.rose, fontWeight: 700 }}>
                工作区容量：仅容纳 2 块
              </span>
            </div>
            <div style={{ display: 'flex', gap: '14px' }}>
              <div
                style={{
                  flex: 1,
                  height: '56px',
                  background: frame > 200 ? 'rgba(45, 212, 191, 0.3)' : 'rgba(15, 23, 42, 0.6)',
                  border: '1px solid #2dd4bf',
                  borderRadius: '10px',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  color: '#fff',
                  fontWeight: 700,
                  fontSize: '15px',
                }}
              >
                {frame > 200 ? '正在快排：块 B1' : '输入缓冲区 1 (空)'}
              </div>
              <div
                style={{
                  flex: 1,
                  height: '56px',
                  background: frame > 230 ? 'rgba(45, 212, 191, 0.3)' : 'rgba(15, 23, 42, 0.6)',
                  border: '1px solid #2dd4bf',
                  borderRadius: '10px',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  color: '#fff',
                  fontWeight: 700,
                  fontSize: '15px',
                }}
              >
                {frame > 230 ? '正在快排：块 B2' : '输入缓冲区 2 (空)'}
              </div>
            </div>
          </div>
        </div>

        {/* 右侧：核心痛点与考研黄金法则 */}
        <div
          style={{
            display: 'flex',
            flexDirection: 'column',
            gap: '24px',
            transform: `translateY(${interpolate(springCard, [0, 1], [30, 0])}px)`,
            opacity: springCard,
          }}
        >
          {/* 黄金考点 1 */}
          <div
            style={{
              background: 'rgba(15, 23, 42, 0.85)',
              border: '1px solid rgba(244, 63, 94, 0.35)',
              borderRadius: '20px',
              padding: '26px 30px',
              boxShadow: '0 10px 30px rgba(0,0,0,0.4)',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '10px' }}>
              <span style={{ fontSize: '24px' }}>🚨</span>
              <span style={{ fontSize: '22px', fontWeight: 800, color: theme.colors.rose }}>
                核心矛盾：内部排序算法全线失效
              </span>
            </div>
            <p style={{ fontSize: '16px', color: theme.colors.textSecondary, lineHeight: 1.6, margin: 0 }}>
              无论是快排、堆排还是归并，都默认<strong style={{ color: '#fff' }}>全部数据能塞进内存</strong>。
              面对海量数据（如几百吉字节），只能以【外存块】为单位反复倒腾交换，这就是外部排序！
            </p>
          </div>

          {/* 黄金考点 2：物理黄金准绳 */}
          <div
            style={{
              background: 'rgba(15, 23, 42, 0.85)',
              border: '1px solid rgba(251, 191, 36, 0.4)',
              borderRadius: '20px',
              padding: '26px 30px',
              boxShadow: theme.shadows.glowAmber,
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '10px' }}>
              <span style={{ fontSize: '24px' }}>⚖️</span>
              <span style={{ fontSize: '22px', fontWeight: 800, color: theme.colors.amber }}>
                考研 408 绝对准绳：只算外存 I/O 读写次数
              </span>
            </div>
            <div
              style={{
                background: 'rgba(2, 6, 23, 0.7)',
                padding: '16px',
                borderRadius: '12px',
                fontFamily: theme.fonts.mono,
                fontSize: '18px',
                color: '#fef08a',
                border: '1px solid rgba(251,191,36,0.3)',
                textAlign: 'center',
                marginBottom: '12px',
              }}
            >
              总时间 = 内部排序时间 + 内部归并时间 + <span style={{ color: '#f43f5e', fontWeight: 900 }}>外存 I/O 时间(绝对大头)</span>
            </div>
            <p style={{ fontSize: '15px', color: theme.colors.textSecondary, lineHeight: 1.6, margin: 0 }}>
              内存里的比较和移动耗时是微秒甚至纳秒级；机械磁盘寻道或闪存 I/O 是毫秒级！
              因此，<strong style={{ color: theme.colors.amber }}>谁能减少读写磁盘的块数，谁就是王者！</strong>
            </p>
          </div>
        </div>
      </div>

      {/* 底部按时间轴演进的通俗字幕 */}
      {frame < 220 && (
        <Subtitle
          text="如果你有 16GB 的海量数据，但电脑内存只有 1GB，怎么对它排序？"
          highlightWords={['16GB', '1GB', '排序']}
          teacherTip="408情境设问"
          startFrame={0}
          durationFrames={220}
        />
      )}
      {frame >= 220 && frame < 460 && (
        <Subtitle
          text="内存根本放不下！必须分批读入内存排好序、再写回外存，这就是【外部排序】！"
          highlightWords={['外部排序', '分批读入', '写回外存']}
          teacherTip="概念第一讲"
          startFrame={220}
          durationFrames={240}
        />
      )}
      {frame >= 460 && (
        <Subtitle
          text="磁盘读写比内存慢 10 万倍！整个外部排序的时间瓶颈全在外存 I/O 读写次数上！"
          highlightWords={['10 万倍', '外存 I/O 读写次数', '绝对瓶颈']}
          teacherTip="408解题死穴"
          startFrame={460}
          durationFrames={260}
        />
      )}
    </div>
  );
};
