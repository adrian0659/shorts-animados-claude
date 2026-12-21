import React from 'react';
import {Composition, staticFile} from 'remotion';
import {Video} from './Video';
import type {Plan} from './tipos';

const vacio: Plan = {escenas: []};

export const Root: React.FC = () => (
  <Composition
    id="Narco"
    component={Video}
    width={1080}
    height={1920}
    fps={30}
    durationInFrames={300}
    defaultProps={{plan: vacio}}
    calculateMetadata={async () => {
      const res = await fetch(staticFile('plan.json'));
      const plan = (await res.json()) as Plan;
      const fps = plan.fps ?? 30;
      const fin = Math.max(0, ...plan.escenas.map((e) => e.fin));
      return {
        fps,
        width: plan.ancho ?? 1080,
        height: plan.alto ?? 1920,
        durationInFrames: Math.max(1, Math.ceil((fin + (plan.cola ?? 0.4)) * fps)),
        props: {plan},
      };
    }}
  />
);
