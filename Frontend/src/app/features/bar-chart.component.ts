import { Component, computed, input } from '@angular/core';

@Component({
  selector: 'app-bar-chart',
  template: `
  <div class="card">
    <div class="font-semibold text-lg mb-4 flex items-center gap-2">
      <span>📊</span>
      <span>{{ title() }}</span>
    </div>
    @if (!data().length) {
      <div class="text-center py-8 text-slate-500 dark:text-slate-400">
        <div class="text-4xl mb-2">📭</div>
        <p>No data available.</p>
      </div>
    }
    @else {
      <svg [attr.viewBox]="'0 0 ' + width() + ' 160'" class="w-full h-40" role="img" [attr.aria-label]="title()">
        @for (d of bars(); track d.label; let i = $index) {
          <rect [attr.x]="d.x" [attr.y]="d.y" [attr.width]="d.w" [attr.height]="d.h" rx="4"
                [attr.fill]="d.color"
                class="transition-all duration-500 ease-out hover:opacity-80 cursor-pointer"
                style="animation: growUp 0.6s ease-out; animation-delay: calc(var(--i) * 0.1s);"
                [style.--i]="i">
            <title>{{ d.label }}: {{ d.value }}</title>
          </rect>
          <text [attr.x]="d.x + d.w / 2" y="155" font-size="9" text-anchor="middle" fill="currentColor" class="text-xs font-medium">
            {{ d.label.length > 9 ? d.label.slice(0, 8) + '…' : d.label }}
          </text>
          <text [attr.x]="d.x + d.w / 2" [attr.y]="d.y - 3" font-size="9" text-anchor="middle" fill="currentColor" class="text-xs font-bold">
            {{ d.value }}
          </text>
        }
      </svg>
    }
  </div>`,
  styles: `
    :host {
      display: block;
    }
    @keyframes growUp {
      from {
        transform: scaleY(0);
        transform-origin: bottom;
      }
      to {
        transform: scaleY(1);
        transform-origin: bottom;
      }
    }
  `
})
export class BarChartComponent {
  title = input('');
  data = input<{ label: string; value: number }[]>([]);
  width = computed(() => Math.max(300, this.data().length * 60));
  colors = ['#ef4444', '#f59e0b', '#22c55e', '#3b82f6', '#8b5cf6', '#ec4899', '#06b6d4', '#f97316'];
  bars = computed(() => {
    const d = this.data(), max = Math.max(1, ...d.map(x => x.value)), slot = this.width() / Math.max(d.length, 1);
    return d.map((x, i) => {
      const h = (x.value / max) * 110;
      return {
        ...x,
        x: i * slot + slot * 0.15,
        w: slot * 0.7,
        h,
        y: 135 - h,
        color: this.colors[i % this.colors.length]
      };
    });
  });
}
