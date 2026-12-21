import React from 'react';
import { useCurrentFrame } from 'remotion';
import { theme } from '../styles/theme';

export const Background: React.FC = () => {
  const frame = useCurrentFrame();
  const shift = (frame * 0.2) % 40;

  return (
    <div
      style={{
        position: 'absolute',
        width: '100%',
        height: '100%',
        backgroundColor: theme.colors.bgDark,
        overflow: 'hidden',
        zIndex: 0,
      }}
    >
      {/* 科技微光暗纹背景 */}
      <div
        style={{
          position: 'absolute',
          top: -100,
          left: -100,
          width: '700px',
          height: '700px',
          borderRadius: '50%',
          background: 'radial-gradient(circle, rgba(56, 189, 248, 0.12) 0%, rgba(8, 13, 26, 0) 70%)',
          filter: 'blur(40px)',
          transform: `translate(${Math.sin(frame * 0.02) * 30}px, ${Math.cos(frame * 0.02) * 30}px)`,
        }}
      />
      <div
        style={{
          position: 'absolute',
          bottom: -150,
          right: -100,
          width: '800px',
          height: '800px',
          borderRadius: '50%',
          background: 'radial-gradient(circle, rgba(168, 85, 247, 0.1) 0%, rgba(8, 13, 26, 0) 70%)',
          filter: 'blur(50px)',
          transform: `translate(${Math.cos(frame * 0.015) * 40}px, ${Math.sin(frame * 0.015) * 40}px)`,
        }}
      />
      {/* 点阵网格 */}
      <div
        style={{
          position: 'absolute',
          width: '100%',
          height: '100%',
          backgroundImage: `
            linear-gradient(to right, rgba(255, 255, 255, 0.03) 1px, transparent 1px),
            linear-gradient(to bottom, rgba(255, 255, 255, 0.03) 1px, transparent 1px)
          `,
          backgroundSize: '40px 40px',
          backgroundPosition: `${shift}px ${shift}px`,
        }}
      />
      {/* 顶部微光线 */}
      <div
        style={{
          position: 'absolute',
          top: 0,
          left: 0,
          right: 0,
          height: '2px',
          background: 'linear-gradient(90deg, transparent, #38bdf8, #a855f7, transparent)',
        }}
      />
    </div>
  );
};
