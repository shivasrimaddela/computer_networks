import React, { useEffect, useRef } from 'react';
import { Network } from 'vis-network';
import './GraphVisualizer.css';

const GraphVisualizer = ({ adjacencyMatrix }) => {
  const containerRef = useRef(null);

  useEffect(() => {
    if (!containerRef.current || !adjacencyMatrix.length) return;

    const nodes = [];
    const edges = [];
    const n = adjacencyMatrix.length;
    for (let i = 0; i < n; i++) {
      nodes.push({ id: i, label: `Router ${i + 1}` });
      for (let j = i + 1; j < n; j++) {
        if (adjacencyMatrix[i][j] !== 0) {
          edges.push({
            from: i,
            to: j,
            label: String(adjacencyMatrix[i][j]),
            color: '#848484',
            font: { align: 'top' },
          });
        }
      }
    }

    const data = { nodes, edges };
    const options = {
      edges: { color: { color: '#848484' }, font: { align: 'horizontal' } },
      nodes: {
        shape: 'circle',
        size: 22,
        color: { background: '#4bb4f8', border: '#1976d2' },
        font: { color: '#1c263b', size: 17 },
        borderWidth: 3,
      },
      layout: { improvedLayout: true },
      physics: { enabled: true, stabilization: { iterations: 200 } },
      interaction: { zoomView: false },
      manipulation: { enabled: false }
    };

    const network = new Network(containerRef.current, data, options);

    return () => network.destroy();
  }, [adjacencyMatrix]);

  return (
    <div className="GraphVisualizer">
      <div ref={containerRef} className="graph-container" />
    </div>
  );
};

export default GraphVisualizer;
