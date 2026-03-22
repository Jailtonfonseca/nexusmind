import React, { useEffect, useRef } from 'react';
import styles from './MemoryGraph.module.css';

interface MemoryItem {
  id: string;
  content: string;
  memory_type: string;
  relevance: number;
}

interface MemoryGraphProps {
  memories: MemoryItem[];
}

export const MemoryGraph: React.FC<MemoryGraphProps> = ({ memories }) => {
  const canvasRef = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    // Set canvas size
    canvas.width = canvas.offsetWidth;
    canvas.height = canvas.offsetHeight;

    const colors: Record<string, string> = {
      fact: '#00D4FF',
      concept: '#8B5CF6',
      preference: '#10B981',
      skill: '#F59E0B',
    };

    // Generate node positions
    const nodes = memories.map((memory, i) => {
      const angle = (i / memories.length) * Math.PI * 2;
      const radius = Math.min(canvas.width, canvas.height) * 0.3;
      const centerX = canvas.width / 2;
      const centerY = canvas.height / 2;

      return {
        id: memory.id,
        x: centerX + Math.cos(angle) * radius,
        y: centerY + Math.sin(angle) * radius,
        radius: 10 + memory.relevance * 15,
        color: colors[memory.memory_type] || '#64748B',
        label: memory.content.substring(0, 20) + '...',
      };
    });

    // Draw connections
    ctx.strokeStyle = 'rgba(100, 116, 139, 0.2)';
    ctx.lineWidth = 1;
    nodes.forEach((node, i) => {
      if (i > 0 && i % 3 === 0) {
        const prevNode = nodes[i - 2 < 0 ? 0 : i - 2];
        ctx.beginPath();
        ctx.moveTo(node.x, node.y);
        ctx.lineTo(prevNode.x, prevNode.y);
        ctx.stroke();
      }
    });

    // Draw nodes
    nodes.forEach((node) => {
      // Glow effect
      const gradient = ctx.createRadialGradient(
        node.x, node.y, 0,
        node.x, node.y, node.radius * 2
      );
      gradient.addColorStop(0, node.color);
      gradient.addColorStop(1, 'transparent');

      ctx.fillStyle = gradient;
      ctx.beginPath();
      ctx.arc(node.x, node.y, node.radius * 2, 0, Math.PI * 2);
      ctx.fill();

      // Node circle
      ctx.fillStyle = node.color;
      ctx.beginPath();
      ctx.arc(node.x, node.y, node.radius, 0, Math.PI * 2);
      ctx.fill();

      // Node label
      ctx.fillStyle = '#F8FAFC';
      ctx.font = '10px Inter';
      ctx.textAlign = 'center';
      ctx.fillText(node.label, node.x, node.y + node.radius + 14);
    });
  }, [memories]);

  return (
    <div className={styles.container}>
      <canvas ref={canvasRef} className={styles.canvas} />
      <div className={styles.legend}>
        <div className={styles.legendItem}>
          <span className={styles.legendDot} style={{ background: '#00D4FF' }} />
          <span>Facts</span>
        </div>
        <div className={styles.legendItem}>
          <span className={styles.legendDot} style={{ background: '#8B5CF6' }} />
          <span>Concepts</span>
        </div>
        <div className={styles.legendItem}>
          <span className={styles.legendDot} style={{ background: '#10B981' }} />
          <span>Preferences</span>
        </div>
        <div className={styles.legendItem}>
          <span className={styles.legendDot} style={{ background: '#F59E0B' }} />
          <span>Skills</span>
        </div>
      </div>
    </div>
  );
};
