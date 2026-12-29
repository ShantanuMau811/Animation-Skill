import React from 'react';
import { Composition } from 'remotion';
import { ToolchainStats, ToolchainTitle } from './Compositions.jsx';

export const RemotionRoot = () => {
  return (
    <>
      <Composition
        id="ToolchainTitle"
        component={ToolchainTitle}
        durationInFrames={75}
        fps={25}
        width={1080}
        height={1920}
        defaultProps={{ title: 'CRYPLUV' }}
      />
      <Composition
        id="RewindTitle"
        component={ToolchainTitle}
        durationInFrames={75}
        fps={25}
        width={1080}
        height={1920}
        defaultProps={{ title: 'REWIND', rollWords: ['10 SECONDS BACK', 'EVERY MISTAKE ERASED', 'ONE PERFECT DAY'], subtitle: 'WHAT IF YOU COULD GO BACK?' }}
      />
      <Composition
        id="RewindStats"
        component={ToolchainStats}
        durationInFrames={100}
        fps={25}
        width={1080}
        height={1920}
        defaultProps={{ amount: 240, prefix: '', caption: 'SECONDS REWOUND', chartLabel: 'REWINDS', flag: 'ONE PERFECT DAY' }}
      />
      <Composition
        id="ToolchainStats"
        component={ToolchainStats}
        durationInFrames={100}
        fps={25}
        width={1080}
        height={1920}
        defaultProps={{ amount: 48250 }}
      />
    </>
  );
};
