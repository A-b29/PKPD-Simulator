declare module "react-plotly.js" {
  import * as React from "react";

  export interface PlotProps {
    data?: any[];
    layout?: any;
    config?: any;
    style?: React.CSSProperties;
    onInitialized?: (figure: any, graphDiv: HTMLDivElement) => void;
    onUpdate?: (figure: any, graphDiv: HTMLDivElement) => void;
    onError?: (err: any) => void;
    divId?: string;
  }

  const Plot: React.FC<PlotProps>;
  export default Plot;
}
