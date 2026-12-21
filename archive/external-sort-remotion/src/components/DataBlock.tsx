import React from 'react';
import { theme } from '../styles/theme';

export interface DataBlockProps {
  val: number | string;
  label?: string;
  state?: 'normal' | 'highlight' | 'winner' | 'loser' | 'frozen' | 'active';
  size?: 'sm' | 'md' | 'lg';
  style?: React.CSSProperties;
}

export const DataBlock: React.FC<DataBlockProps> = ({
  val,
  label,
  state = 'normal',
  size = 'md',
  style,
}) => {
  const sizeMap = {
    sm: { width: '56px', height: '56px', fontSize: '20px', labelSize: '11px', radius: '10px' },
    md: { width: '76px', height: '76px', fontSize: '28px', labelSize: '13px', radius: '14px' },
    lg: { width: '96px', height: '96px', fontSize: '36px', labelSize: '14px', radius: '18px' },
  };

  const currentSize = sizeMap[size];

  const stateStyles = {
    normal: {
      bg: 'linear-gradient(135deg, rgba(30, 41, 59, 0.95), rgba(15, 23, 42, 0.95))',
      border: '1px solid rgba(56, 189, 248, 0.3)',
      color: theme.colors.textPrimary,
      glow: 'none',
      labelColor: theme.colors.cyan,
    },
    active: {
      bg: 'linear-gradient(135deg, rgba(14, 165, 233, 0.3), rgba(2, 132, 199, 0.2))',
      border: '2px solid #38bdf8',
      color: '#fff',
      glow: theme.shadows.glowCyan,
      labelColor: '#38bdf8',
    },
    highlight: {
      bg: 'linear-gradient(135deg, rgba(245, 158, 11, 0.3), rgba(217, 119, 6, 0.2))',
      border: '2px solid #fbbf24',
      color: '#fef08a',
      glow: theme.shadows.glowAmber,
      labelColor: '#fbbf24',
    },
    winner: {
      bg: 'linear-gradient(135deg, rgba(16, 185, 129, 0.35), rgba(5, 150, 105, 0.25))',
      border: '2px solid #34d399',
      color: '#a7f3d0',
      glow: theme.shadows.glowEmerald,
      labelColor: '#34d399',
    },
    loser: {
      bg: 'linear-gradient(135deg, rgba(244, 63, 94, 0.35), rgba(225, 29, 72, 0.25))',
      border: '2px solid #fb7185',
      color: '#fecdd3',
      glow: theme.shadows.glowRose,
      labelColor: '#fb7185',
    },
    frozen: {
      bg: 'linear-gradient(135deg, rgba(51, 65, 85, 0.8), rgba(30, 41, 59, 0.8))',
      border: '2px dashed #64748b',
      color: '#94a3b8',
      glow: 'none',
      labelColor: '#64748b',
    },
  };

  const activeStyle = stateStyles[state];

  return (
    <div
      style={{
        width: currentSize.width,
        height: currentSize.height,
        background: activeStyle.bg,
        border: activeStyle.border,
        borderRadius: currentSize.radius,
        display: 'flex',
        flexDirection: 'column',
        justifyContent: 'center',
        alignItems: 'center',
        boxShadow: `${activeStyle.glow}, 0 8px 20px rgba(0,0,0,0.4)`,
        position: 'relative',
        transition: 'all 0.3s ease',
        fontFamily: theme.fonts.mono,
        userSelect: 'none',
        ...style,
      }}
    >
      {/* 顶部段号或索引标识 */}
      {label && (
        <span
          style={{
            position: 'absolute',
            top: '4px',
            fontSize: currentSize.labelSize,
            color: activeStyle.labelColor,
            fontWeight: 700,
            letterSpacing: '0.5px',
          }}
        >
          {label}
        </span>
      )}

      {/* 核心数值 */}
      <span
        style={{
          fontSize: currentSize.fontSize,
          fontWeight: 800,
          color: activeStyle.color,
          marginTop: label ? '8px' : 0,
        }}
      >
        {val}
      </span>

      {/* 冰冻徽章 */}
      {state === 'frozen' && (
        <span
          style={{
            position: 'absolute',
            bottom: '4px',
            fontSize: '12px',
            background: 'rgba(71, 85, 105, 0.9)',
            color: '#e2e8f0',
            padding: '1px 6px',
            borderRadius: '4px',
            fontWeight: 700,
          }}
        >
          ❄️冻结
        </span>
      )}
    </div>
  );
};
