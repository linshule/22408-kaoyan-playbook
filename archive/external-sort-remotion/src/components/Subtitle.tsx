import React from 'react';
import { interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { theme } from '../styles/theme';

interface SubtitleProps {
  text: string;
  highlightWords?: string[];
  teacherTip?: string;
  startFrame?: number;
  durationFrames?: number;
}

export const Subtitle: React.FC<SubtitleProps> = ({
  text,
  highlightWords = [],
  teacherTip = '408名师点拨',
  startFrame = 0,
  durationFrames,
}) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  const activeDuration = durationFrames || durationInFrames - startFrame;
  const relativeFrame = frame - startFrame;

  if (relativeFrame < 0 || relativeFrame > activeDuration) {
    return null;
  }

  // 进场动画
  const enterSpring = spring({
    frame: relativeFrame,
    fps,
    config: { damping: 15, stiffness: 120 },
  });

  // 退场动画
  const exitFrames = 15;
  const isExiting = relativeFrame > activeDuration - exitFrames;
  const exitProgress = isExiting ? (relativeFrame - (activeDuration - exitFrames)) / exitFrames : 0;

  const opacity = interpolate(enterSpring, [0, 1], [0, 1]) * (1 - exitProgress);
  const translateY = interpolate(enterSpring, [0, 1], [30, 0]) + exitProgress * 15;

  // 渲染带有高亮的高质感字幕文本
  const renderHighlightedText = () => {
    let parts: React.ReactNode[] = [text];

    highlightWords.forEach((word) => {
      const newParts: React.ReactNode[] = [];
      parts.forEach((part) => {
        if (typeof part === 'string' && part.includes(word)) {
          const split = part.split(word);
          split.forEach((sub, i) => {
            newParts.push(sub);
            if (i < split.length - 1) {
              newParts.push(
                <span
                  key={`${word}-${i}`}
                  style={{
                    color: theme.colors.amber,
                    fontWeight: 800,
                    textShadow: '0 0 12px rgba(251, 191, 36, 0.4)',
                    padding: '0 2px',
                  }}
                >
                  {word}
                </span>
              );
            }
          });
        } else {
          newParts.push(part);
        }
      });
      parts = newParts;
    });

    return parts;
  };

  return (
    <div
      style={{
        position: 'absolute',
        bottom: '36px',
        left: '50%',
        transform: `translateX(-50%) translateY(${translateY}px)`,
        opacity,
        zIndex: 60,
        width: 'auto',
        maxWidth: '1500px',
        fontFamily: theme.fonts.sans,
      }}
    >
      <div
        style={{
          background: 'rgba(15, 23, 42, 0.88)',
          backdropFilter: 'blur(16px)',
          border: '1px solid rgba(56, 189, 248, 0.25)',
          borderRadius: '16px',
          padding: '16px 36px',
          display: 'flex',
          alignItems: 'center',
          gap: '24px',
          boxShadow: '0 12px 36px rgba(0, 0, 0, 0.6), 0 0 20px rgba(56, 189, 248, 0.15)',
        }}
      >
        {/* 讲师/口诀标签 */}
        <div
          style={{
            background: 'linear-gradient(135deg, #0ea5e9, #6366f1)',
            padding: '6px 14px',
            borderRadius: '8px',
            fontSize: '15px',
            fontWeight: 800,
            color: '#fff',
            whiteSpace: 'nowrap',
            display: 'flex',
            alignItems: 'center',
            gap: '6px',
            boxShadow: theme.shadows.glowCyan,
          }}
        >
          <span>🎙️</span>
          <span>{teacherTip}</span>
        </div>

        {/* 字幕正文 */}
        <div
          style={{
            fontSize: '22px',
            lineHeight: 1.45,
            color: theme.colors.textPrimary,
            letterSpacing: '0.5px',
            fontWeight: 500,
          }}
        >
          {renderHighlightedText()}
        </div>
      </div>
    </div>
  );
};
