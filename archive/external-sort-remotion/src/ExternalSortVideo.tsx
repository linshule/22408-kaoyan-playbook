import React from 'react';
import { Series } from 'remotion';
import { Scene1_Intro } from './scenes/Scene1_Intro';
import { Scene2_TwoPassModel } from './scenes/Scene2_TwoPassModel';
import { Scene3_LoserTree } from './scenes/Scene3_LoserTree';
import { Scene4_ReplacementSelection } from './scenes/Scene4_ReplacementSelection';
import { Scene5_OptimalMergeTree } from './scenes/Scene5_OptimalMergeTree';
import { Scene6_Outro } from './scenes/Scene6_Outro';

export const ExternalSortVideo: React.FC = () => {
  return (
    <Series>
      {/* 第 1 幕：外部排序的基本矛盾与 I/O 准绳 (12秒 = 720帧) */}
      <Series.Sequence durationInFrames={720}>
        <Scene1_Intro />
      </Series.Sequence>

      {/* 第 2 幕：外部排序两阶段模型与 I/O 精确核算法则 (15秒 = 900帧) */}
      <Series.Sequence durationInFrames={900}>
        <Scene2_TwoPassModel />
      </Series.Sequence>

      {/* 第 3 幕：神兵利器一·败者树 (18秒 = 1080帧) */}
      <Series.Sequence durationInFrames={1080}>
        <Scene3_LoserTree />
      </Series.Sequence>

      {/* 第 4 幕：神兵利器二·置换-选择排序 (18秒 = 1080帧) */}
      <Series.Sequence durationInFrames={1080}>
        <Scene4_ReplacementSelection />
      </Series.Sequence>

      {/* 第 5 幕：神兵利器三·最佳归并树与虚段补充 (18秒 = 1080帧) */}
      <Series.Sequence durationInFrames={1080}>
        <Scene5_OptimalMergeTree />
      </Series.Sequence>

      {/* 第 6 幕：终章·外部排序全章知识矩阵与避坑军规 (12秒 = 720帧) */}
      <Series.Sequence durationInFrames={720}>
        <Scene6_Outro />
      </Series.Sequence>
    </Series>
  );
};
