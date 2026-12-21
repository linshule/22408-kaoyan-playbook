import React from 'react';
import { theme } from '../styles/theme';

interface FormulaBoxProps {
  title: string;
  formula: string;
  explanation: string;
  badge?: string;
  accentColor?: string;
  style?: React.CSSProperties;
}

export const FormulaBox: React.FC<FormulaBoxProps> = ({
  title,
  formula,
  explanation,
  badge = '408必背公式',
  accentColor = theme.colors.cyan,
  style,
}) => {
  return (
    <div
      style={{
        background: 'rgba(15, 23, 42, 0.85)',
        backdropFilter: 'blur(16px)',
        border: `1px solid ${accentColor}44`,
        borderRadius: '16px',
        padding: '24px 28px',
        boxShadow: `0 12px 30px rgba(0,0,0,0.5), 0 0 20px ${accentColor}22`,
        fontFamily: theme.fonts.sans,
        position: 'relative',
        overflow: 'hidden',
        ...style,
      }}
    >
      {/* 顶部饰条 */}
      <div
        style={{
          position: 'absolute',
          top: 0,
          left: 0,
          right: 0,
          height: '3px',
          background: `linear-gradient(90deg, ${accentColor}, transparent)`,
        }}
      />

      {/* 标题栏 */}
      <div
        style={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          marginBottom: '16px',
        }}
      >
        <span style={{ fontSize: '19px', fontWeight: 800, color: theme.colors.textPrimary }}>
          {title}
        </span>
        <span
          style={{
            fontSize: '13px',
            fontWeight: 800,
            color: accentColor,
            background: `${accentColor}1a`,
            border: `1px solid ${accentColor}55`,
            padding: '3px 10px',
            borderRadius: '6px',
            fontFamily: theme.fonts.mono,
          }}
        >
          {badge}
        </span>
      </div>

      {/* 公式主体 */}
      <div
        style={{
          background: 'rgba(2, 6, 23, 0.65)',
          border: '1px solid rgba(255,255,255,0.08)',
          borderRadius: '12px',
          padding: '16px 20px',
          fontFamily: theme.fonts.mono,
          fontSize: '24px',
          fontWeight: 800,
          color: theme.colors.amber,
          textAlign: 'center',
          letterSpacing: '1px',
          textShadow: '0 0 16px rgba(251, 191, 36, 0.3)',
          marginBottom: '14px',
        }}
      >
        {formula}
      </div>

      {/* 人话白话解构 */}
      <div
        style={{
          fontSize: '15px',
          color: theme.colors.textSecondary,
          lineHeight: 1.6,
          display: 'flex',
          alignItems: 'flex-start',
          gap: '8px',
        }}
      >
        <span style={{ color: accentColor, fontWeight: 700 }}>💡 考点解构:</span>
        <span>{explanation}</span>
      </div>
    </div>
  );
};
