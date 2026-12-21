import React from 'react';
import { interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { theme } from '../styles/theme';

interface HeaderProps {
  sceneNum: string;
  totalScenes?: string;
  title: string;
  subtitle: string;
}

export const Header: React.FC<HeaderProps> = ({
  sceneNum,
  totalScenes = '06',
  title,
  subtitle,
}) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  const progress = Math.min(1, Math.max(0, frame / durationInFrames));

  const enter = spring({
    frame,
    fps,
    config: { damping: 14, stiffness: 100 },
  });

  const opacity = interpolate(enter, [0, 1], [0, 1]);
  const translateY = interpolate(enter, [0, 1], [-20, 0]);

  return (
    <div
      style={{
        position: 'absolute',
        top: 0,
        left: 0,
        right: 0,
        padding: '36px 64px 20px 64px',
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center',
        zIndex: 50,
        opacity,
        transform: `translateY(${translateY}px)`,
        fontFamily: theme.fonts.sans,
      }}
    >
      <div style={{ display: 'flex', alignItems: 'center', gap: '20px' }}>
        {/* 徽章 */}
        <div
          style={{
            background: 'linear-gradient(135deg, #0284c7 0%, #0369a1 100%)',
            padding: '6px 14px',
            borderRadius: '8px',
            fontSize: '18px',
            fontWeight: 800,
            color: '#fff',
            letterSpacing: '1px',
            boxShadow: theme.shadows.glowCyan,
            border: '1px solid rgba(255,255,255,0.2)',
          }}
        >
          408 数据结构
        </div>

        {/* 章节号与标题 */}
        <div>
          <div style={{ display: 'flex', alignItems: 'baseline', gap: '12px' }}>
            <span
              style={{
                fontSize: '28px',
                fontWeight: 900,
                color: theme.colors.cyan,
                fontFamily: theme.fonts.mono,
              }}
            >
              SCENE {sceneNum}
            </span>
            <span style={{ fontSize: '28px', fontWeight: 800, color: theme.colors.textPrimary }}>
              {title}
            </span>
          </div>
          <div style={{ fontSize: '16px', color: theme.colors.textSecondary, marginTop: '4px' }}>
            {subtitle}
          </div>
        </div>
      </div>

      {/* 右侧进度与总集 */}
      <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'flex-end', gap: '8px' }}>
        <div style={{ fontSize: '15px', color: theme.colors.textMuted, fontFamily: theme.fonts.mono }}>
          CHAPTER <span style={{ color: theme.colors.cyan, fontWeight: 700 }}>{sceneNum}</span> / {totalScenes}
        </div>
        <div
          style={{
            width: '180px',
            height: '6px',
            background: 'rgba(255,255,255,0.1)',
            borderRadius: '999px',
            overflow: 'hidden',
          }}
        >
          <div
            style={{
              width: `${progress * 100}%`,
              height: '100%',
              background: 'linear-gradient(90deg, #38bdf8, #10b981)',
              borderRadius: '999px',
            }}
          />
        </div>
      </div>
    </div>
  );
};
