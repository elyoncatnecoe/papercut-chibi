<filter id="fine" x="-35%" y="-45%" width="170%" height="200%" color-interpolation-filters="sRGB">
  <feGaussianBlur in="SourceAlpha" stdDeviation="0.82" result="soft"/>
  <feOffset in="soft" dx="0.05" dy="1.45" result="cast"/>
  <feFlood flood-color="#392031" flood-opacity="0.32"/>
  <feComposite in2="cast" operator="in" result="shadow"/>
  <feOffset in="SourceAlpha" dx="0.3" dy="0.72" result="thickness"/>
  <feFlood flood-color="#633d43" flood-opacity=".46"/>
  <feComposite in2="thickness" operator="in" result="cut"/>
  <feComposite in="SourceAlpha" in2="thickness" operator="out" result="top"/>
  <feFlood flood-color="#fff8dc" flood-opacity=".61"/>
  <feComposite in2="top" operator="in" result="lip"/>
  <feMerge><feMergeNode in="shadow"/><feMergeNode in="cut"/><feMergeNode in="SourceGraphic"/><feMergeNode in="lip"/></feMerge>
</filter>
<filter id="lift" x="-35%" y="-45%" width="170%" height="200%" color-interpolation-filters="sRGB">
  <feGaussianBlur in="SourceAlpha" stdDeviation="1.8" result="soft"/>
  <feOffset in="soft" dx="1.1" dy="3.6" result="cast"/>
  <feFlood flood-color="#392031" flood-opacity="0.34"/>
  <feComposite in2="cast" operator="in" result="shadow"/>
  <feOffset in="SourceAlpha" dx="0.3" dy="1.1" result="thickness"/>
  <feFlood flood-color="#633d43" flood-opacity=".46"/>
  <feComposite in2="thickness" operator="in" result="cut"/>
  <feComposite in="SourceAlpha" in2="thickness" operator="out" result="top"/>
  <feFlood flood-color="#fff8dc" flood-opacity=".61"/>
  <feComposite in2="top" operator="in" result="lip"/>
  <feMerge><feMergeNode in="shadow"/><feMergeNode in="cut"/><feMergeNode in="SourceGraphic"/><feMergeNode in="lip"/></feMerge>
</filter>
<filter id="float" x="-35%" y="-45%" width="170%" height="200%" color-interpolation-filters="sRGB">
  <feGaussianBlur in="SourceAlpha" stdDeviation="3.7" result="soft"/>
  <feOffset in="soft" dx="2.6" dy="7.4" result="cast"/>
  <feFlood flood-color="#392031" flood-opacity="0.38"/>
  <feComposite in2="cast" operator="in" result="shadow"/>
  <feOffset in="SourceAlpha" dx="0.3" dy="1.6" result="thickness"/>
  <feFlood flood-color="#633d43" flood-opacity=".46"/>
  <feComposite in2="thickness" operator="in" result="cut"/>
  <feComposite in="SourceAlpha" in2="thickness" operator="out" result="top"/>
  <feFlood flood-color="#fff8dc" flood-opacity=".61"/>
  <feComposite in2="top" operator="in" result="lip"/>
  <feMerge><feMergeNode in="shadow"/><feMergeNode in="cut"/><feMergeNode in="SourceGraphic"/><feMergeNode in="lip"/></feMerge>
</filter>
<filter id="paper" x="-5%" y="-5%" width="110%" height="110%" color-interpolation-filters="sRGB">
  <feTurbulence type="fractalNoise" baseFrequency=".52 .65" numOctaves="3" seed="16" result="tooth"/>
  <feTurbulence type="fractalNoise" baseFrequency=".085 .38" numOctaves="2" seed="71" result="fibers"/>
  <feComposite in="tooth" in2="fibers" operator="arithmetic" k2=".67" k3=".33"/>
  <feColorMatrix type="matrix" values="1.9 1.1 0 0 -1  1.9 1.1 0 0 -1  1.9 1.1 0 0 -1  0 0 0 0 1"/>
  <feComposite in2="SourceGraphic" operator="in" result="pulp"/>
  <feComposite in="SourceGraphic" in2="pulp" operator="arithmetic" k2=".918" k3=".082"/>
</filter>
