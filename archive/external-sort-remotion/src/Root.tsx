import React from 'react';
import { Composition } from 'remotion';
import { ExternalSortVideo } from './ExternalSortVideo';
import { Scene1_Intro } from './scenes/Scene1_Intro';
import { Scene2_TwoPassModel } from './scenes/Scene2_TwoPassModel';
import { Scene3_LoserTree } from './scenes/Scene3_LoserTree';
import { Scene4_ReplacementSelection } from './scenes/Scene4_ReplacementSelection';
import { Scene5_OptimalMergeTree } from './scenes/Scene5_OptimalMergeTree';
import { Scene6_Outro } from './scenes/Scene6_Outro';

export const Root: React.FC = () => {
  return (
    <>
      {/* 完整全卷精讲长视频 (93秒 / 5580帧 / 1080p 60fps) */}
      <Composition
        id="ExternalSortFullVideo"
        component={ExternalSortVideo}
        durationInFrames={5580}
        fps={60}
        width={1920}
        height={1080}
      />

      {/* 单幕独立预览 Compositions (便于在 Remotion Studio 中精准调优) */}
      <Composition
        id="Scene1-Intro"
        component={Scene1_Intro}
        durationInFrames={720}
        fps={60}
        width={1920}
        height={1080}
      />
      <Composition
        id="Scene2-TwoPassModel"
        component={Scene2_TwoPassModel}
        durationInFrames={900}
        fps={60}
        width={1920}
        height={1080}
      />
      <Composition
        id="Scene3-LoserTree"
        component={Scene3_LoserTree}
        durationInFrames={1080}
        fps={60}
        width={1920}
        height={1080}
      />
      <Composition
        id="Scene4-ReplacementSelection"
        component={Scene4_ReplacementSelection}
        durationInFrames={1080}
        fps={60}
        width={1920}
        height={1080}
      />
      <Composition
        id="Scene5-OptimalMergeTree"
        component={Scene5_OptimalMergeTree}
        durationInFrames={1080}
        fps={60}
        width={1920}
        height={1080}
      />
      <Composition
        id="Scene6-Outro"
        component={Scene6_Outro}
        durationInFrames={720}
        fps={60}
        width={1920}
        height={1080}
      />
    </>
  );
};
