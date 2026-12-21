import React from 'react';
import { interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { Background } from '../components/Background';
import { Header } from '../components/Header';
import { Subtitle } from '../components/Subtitle';
import { theme } from '../styles/theme';

export const Scene6_Outro: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const cardSpring = spring({ frame: frame - 15, fps, config: { damping: 14 } });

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
        sceneNum="06"
        title="外部排序全章知识矩阵与考场避坑军规"
        subtitle="三大神器核心联动，408 试卷考点一览无余，一网打尽！"
      />

      <div
        style={{
          position: 'absolute',
          top: '125px',
          left: '60px',
          right: '60px',
          bottom: '120px',
          display: 'flex',
          flexDirection: 'column',
          gap: '20px',
          transform: `scale(${cardSpring})`,
          opacity: cardSpring,
        }}
      >
        {/* 全章三大神器联动矩阵对比表 */}
        <div
          style={{
            background: 'rgba(15, 23, 42, 0.85)',
            border: '1px solid rgba(56, 189, 248, 0.3)',
            borderRadius: '20px',
            padding: '24px 30px',
            boxShadow: '0 15px 35px rgba(0,0,0,0.5)',
          }}
        >
          <div
            style={{
              fontSize: '20px',
              fontWeight: 800,
              color: theme.colors.cyan,
              marginBottom: '16px',
              display: 'flex',
              alignItems: 'center',
              gap: '10px',
            }}
          >
            <span>📊</span>
            <span>外部排序核心技术矩阵 (考研 408 核心对照)</span>
          </div>

          <table
            style={{
              width: '100%',
              borderCollapse: 'collapse',
              fontSize: '15px',
              color: theme.colors.textPrimary,
              textAlign: 'left',
            }}
          >
            <thead>
              <tr style={{ borderBottom: '2px solid rgba(56, 189, 248, 0.4)' }}>
                <th style={{ padding: '12px 14px', color: theme.colors.cyan }}>核心神器</th>
                <th style={{ padding: '12px 14px', color: theme.colors.rose }}>解决什么致命痛点</th>
                <th style={{ padding: '12px 14px', color: theme.colors.emerald }}>核心工作机制</th>
                <th style={{ padding: '12px 14px', color: theme.colors.amber }}>考研核心公式 / 结论</th>
              </tr>
            </thead>
            <tbody>
              <tr style={{ borderBottom: '1px solid rgba(255, 255, 255, 0.08)' }}>
                <td style={{ padding: '14px', fontWeight: 800, color: theme.colors.cyan }}>
                  🌲 败者树 (Loser Tree)
                </td>
                <td style={{ padding: '14px', color: theme.colors.textSecondary }}>
                  多路归并 (大 k) 时内存线性比较太慢
                </td>
                <td style={{ padding: '14px', color: theme.colors.textSecondary }}>
                  败者存内部结点，胜者沿树上升，新数单路比武
                </td>
                <td
                  style={{
                    padding: '14px',
                    fontFamily: theme.fonts.mono,
                    fontWeight: 800,
                    color: theme.colors.amber,
                  }}
                >
                  比较次数：⌈ log₂ k ⌉ 次
                </td>
              </tr>
              <tr style={{ borderBottom: '1px solid rgba(255, 255, 255, 0.08)' }}>
                <td style={{ padding: '14px', fontWeight: 800, color: theme.colors.emerald }}>
                  ❄️ 置换-选择排序
                </td>
                <td style={{ padding: '14px', color: theme.colors.textSecondary }}>
                  传统内排初始段长死死卡在内存容量 w
                </td>
                <td style={{ padding: '14px', color: theme.colors.textSecondary }}>
                  新数 &lt; 刚才输出数则冻结，全冻结开启下一段
                </td>
                <td
                  style={{
                    padding: '14px',
                    fontFamily: theme.fonts.mono,
                    fontWeight: 800,
                    color: theme.colors.amber,
                  }}
                >
                  平均初始段长 ≈ 2w
                </td>
              </tr>
              <tr>
                <td style={{ padding: '14px', fontWeight: 800, color: theme.colors.amber }}>
                  ⚖️ 最佳归并树
                </td>
                <td style={{ padding: '14px', color: theme.colors.textSecondary }}>
                  各归并段长短不一时盲目合并导致 I/O 巨亏
                </td>
                <td style={{ padding: '14px', color: theme.colors.textSecondary }}>
                  k 叉哈夫曼树贪心自底向上合并，短段先并
                </td>
                <td
                  style={{
                    padding: '14px',
                    fontFamily: theme.fonts.mono,
                    fontWeight: 800,
                    color: theme.colors.amber,
                  }}
                >
                  总 I/O = 2 × WPL (缺人先补虚段)
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        {/* 考场四大避坑军规 */}
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '16px' }}>
          {[
            {
              title: '① I/O 乘以 2 铁律',
              content: '每趟归并所有数据必须 1 次读入 + 1 次写回，每趟就是 2N 次！算总 I/O 别忘了乘 2！',
              color: theme.colors.rose,
            },
            {
              title: '② 向上取整铁律',
              content: '归并趟数 S = ⌈log_k r⌉ 必须向上取整！最后一趟即使没排满，也算完整一趟！',
              color: theme.colors.amber,
            },
            {
              title: '③ 败者树单次比较',
              content: 'k 个叶子建树需 k-1 次；但每次选出最小值并调整，只需要 ⌈log₂ k⌉ 次比较！',
              color: theme.colors.cyan,
            },
            {
              title: '④ 虚段权值必须为 0',
              content: '(r - 1) % (k - 1) = u ≠ 0 时，必须补充 (k - 1 - u) 个权为 0 的虚段！先与最小段合并！',
              color: theme.colors.emerald,
            },
          ].map((item, idx) => (
            <div
              key={idx}
              style={{
                background: 'rgba(15, 23, 42, 0.85)',
                border: `1px solid ${item.color}44`,
                borderRadius: '16px',
                padding: '18px 20px',
                display: 'flex',
                flexDirection: 'column',
                gap: '8px',
              }}
            >
              <span style={{ fontSize: '16px', fontWeight: 800, color: item.color }}>
                {item.title}
              </span>
              <span style={{ fontSize: '13.5px', color: theme.colors.textSecondary, lineHeight: 1.5 }}>
                {item.content}
              </span>
            </div>
          ))}
        </div>
      </div>

      {/* 底部字幕 */}
      {frame < 360 && (
        <Subtitle
          text="外部排序三大神器：败者树提速内部比较、置换选择加长初始段、最佳归并树省尽 I/O！"
          highlightWords={['败者树', '置换选择', '最佳归并树']}
          teacherTip="全景收束"
          startFrame={0}
          durationFrames={360}
        />
      )}
      {frame >= 360 && (
        <Subtitle
          text="牢记 I/O 必乘 2、趟数必向上取整、缺人必补虚段！祝 22408 考研初试旗开得胜！"
          highlightWords={['I/O 必乘 2', '趟数必向上取整', '缺人必补虚段', '旗开得胜']}
          teacherTip="考前祝愿"
          startFrame={360}
          durationFrames={360}
        />
      )}
    </div>
  );
};
