/**
 * A2UI Theme Configuration
 *
 * This file defines the visual styling for A2UI components.
 */

import * as v0_8 from '@a2ui/lit/0.8';

/** Elements */

const a = {
  'typography-f-sf': true,
  'typography-fs-n': true,
  'typography-w-500': true,
  'layout-as-n': true,
  'layout-dis-iflx': true,
  'layout-al-c': true,
};

const audio = {
  'layout-w-100': true,
};

const body = {
  'typography-f-s': true,
  'typography-fs-n': true,
  'typography-w-400': true,
  'layout-mt-0': true,
  'layout-mb-2': true,
  'typography-sz-bm': true,
  'color-c-n10': true,
};

const button = {
  'typography-f-sf': true,
  'typography-fs-n': true,
  'typography-w-500': true,
  'layout-pt-3': true,
  'layout-pb-3': true,
  'layout-pl-5': true,
  'layout-pr-5': true,
  'layout-mb-1': true,
  'border-br-16': true,
  'border-bw-0': true,
  'border-c-n70': true,
  'border-bs-s': true,
  'color-bgc-s30': true,
  'color-c-n100': true,
  'behavior-ho-80': true,
};

const heading = {
  'typography-f-sf': true,
  'typography-fs-n': true,
  'typography-w-500': true,
  'layout-mt-0': true,
  'layout-mb-2': true,
  'color-c-n10': true,
};

const h1 = {
  ...heading,
  'typography-sz-tl': true,
};

const h2 = {
  ...heading,
  'typography-sz-tm': true,
};

const h3 = {
  ...heading,
  'typography-sz-ts': true,
};

const iframe = {
  'behavior-sw-n': true,
};

const input = {
  'typography-f-sf': true,
  'typography-fs-n': true,
  'typography-w-400': true,
  'layout-pl-4': true,
  'layout-pr-4': true,
  'layout-pt-2': true,
  'layout-pb-2': true,
  'border-br-6': true,
  'border-bw-1': true,
  'color-bc-s70': true,
  'border-bs-s': true,
  'layout-as-n': true,
  'color-c-n10': true,
};

const p = {
  'typography-f-s': true,
  'typography-fs-n': true,
  'typography-w-400': true,
  'layout-m-0': true,
  'typography-sz-bm': true,
  'layout-as-n': true,
  'color-c-n10': true,
};

const orderedList = {
  'typography-f-s': true,
  'typography-fs-n': true,
  'typography-w-400': true,
  'layout-m-0': true,
  'typography-sz-bm': true,
  'layout-as-n': true,
};

const unorderedList = {
  'typography-f-s': true,
  'typography-fs-n': true,
  'typography-w-400': true,
  'layout-m-0': true,
  'typography-sz-bm': true,
  'layout-as-n': true,
};

const listItem = {
  'typography-f-s': true,
  'typography-fs-n': true,
  'typography-w-400': true,
  'layout-m-0': true,
  'typography-sz-bm': true,
  'layout-as-n': true,
};

const pre = {
  'typography-f-c': true,
  'typography-fs-n': true,
  'typography-w-400': true,
  'typography-sz-bm': true,
  'typography-ws-p': true,
  'layout-as-n': true,
};

const textarea = {
  ...input,
  'layout-r-none': true,
  'layout-fs-c': true,
};

const video = {
  'layout-el-cv': true,
};

// Light mode variants
const aLight = v0_8.Styles.merge(a, { 'color-c-p30': true });
const inputLight = v0_8.Styles.merge(input, { 'color-c-n5': true });
const textareaLight = v0_8.Styles.merge(textarea, { 'color-c-n5': true });
const buttonLight = v0_8.Styles.merge(button, { 'color-c-n100': true });
const h1Light = v0_8.Styles.merge(h1, { 'color-c-n5': true });
const h2Light = v0_8.Styles.merge(h2, { 'color-c-n5': true });
const h3Light = v0_8.Styles.merge(h3, { 'color-c-n5': true });
const bodyLight = v0_8.Styles.merge(body, { 'color-c-n5': true });
const pLight = v0_8.Styles.merge(p, { 'color-c-n60': true });
const preLight = v0_8.Styles.merge(pre, { 'color-c-n35': true });
const orderedListLight = v0_8.Styles.merge(orderedList, { 'color-c-n35': true });
const unorderedListLight = v0_8.Styles.merge(unorderedList, { 'color-c-n35': true });
const listItemLight = v0_8.Styles.merge(listItem, { 'color-c-n35': true });

export const theme: v0_8.Types.Theme = {
  additionalStyles: {
    Card: {
      'min-width': '280px',
    },
    Button: {
      '--n-60': 'var(--n-100)',
    },
  },
  components: {
    AudioPlayer: {},
    Button: {
      'layout-pt-2': true,
      'layout-pb-2': true,
      'layout-pl-5': true,
      'layout-pr-5': true,
      'border-br-8': true,
      'border-bw-0': true,
      'border-bs-s': true,
      'color-bgc-p30': true,
      'color-c-n100': true,
      'behavior-ho-70': true,
    },
    Card: {
      'border-br-12': true,
      'color-bgc-s': true,
      'color-bc-n90': true,
      'border-bw-1': true,
      'border-bs-s': true,
      'layout-p-4': true,
    },
    CheckBox: {
      element: {
        'layout-m-0': true,
        'layout-mr-2': true,
        'layout-p-2': true,
        'border-br-12': true,
        'border-bw-1': true,
        'border-bs-s': true,
        'color-bgc-p100': true,
        'color-bc-p60': true,
        'color-c-n30': true,
      },
      label: {
        'color-c-p30': true,
        'typography-f-sf': true,
        'typography-v-r': true,
        'typography-w-400': true,
        'layout-flx-1': true,
        'typography-sz-ll': true,
      },
      container: {
        'layout-dsp-iflex': true,
        'layout-al-c': true,
      },
    },
    Column: {
      'layout-dis-flx': true,
      'layout-fd-col': true,
      'layout-gap-2': true,
    },
    DateTimeInput: {
      container: {},
      label: {},
      element: {
        'layout-pt-2': true,
        'layout-pb-2': true,
        'layout-pl-3': true,
        'layout-pr-3': true,
        'border-br-6': true,
        'border-bw-1': true,
        'border-bs-s': true,
        'color-bgc-p100': true,
        'color-bc-p60': true,
        'color-c-n30': true,
      },
    },
    Divider: {
      'color-bgc-n90': true,
      'layout-mt-4': true,
      'layout-mb-4': true,
    },
    Image: {
      all: {
        'border-br-8': true,
        'layout-el-cv': true,
        'layout-w-100': true,
      },
      avatar: {},
      header: {},
      icon: {},
      largeFeature: {},
      mediumFeature: {},
      smallFeature: {},
    },
    Icon: {
      'border-br-4': true,
      'layout-p-2': true,
      'color-bgc-n98': true,
      'layout-dsp-flexhor': true,
      'layout-al-c': true,
      'layout-sp-c': true,
    },
    List: {
      'layout-g-2': true,
      'layout-dis-flx': true,
      'layout-fd-col': true,
    },
    Modal: {
      backdrop: { 'color-bbgc-p60_20': true },
      element: {
        'border-br-12': true,
        'color-bgc-s': true,
        'layout-p-4': true,
        'border-bw-1': true,
        'border-bs-s': true,
        'color-bc-n90': true,
      },
    },
    MultipleChoice: {
      container: {},
      label: {},
      element: {},
    },
    Row: {
      'layout-g-2': true,
      'layout-dis-flx': true,
      'layout-fd-row': true,
      'layout-ai-c': true,
    },
    Slider: {
      container: {},
      label: {},
      element: {},
    },
    Tabs: {
      container: {},
      controls: { all: {}, selected: {} },
      element: {},
    },
    Text: {
      all: {
        'layout-w-100': true,
        'color-c-n10': true,
      },
      h1: {
        'typography-f-sf': true,
        'typography-v-r': true,
        'typography-w-600': true,
        'layout-m-0': true,
        'typography-sz-tl': true,
      },
      h2: {
        'typography-f-sf': true,
        'typography-v-r': true,
        'typography-w-600': true,
        'layout-m-0': true,
        'typography-sz-tm': true,
      },
      h3: {
        'typography-f-sf': true,
        'typography-v-r': true,
        'typography-w-500': true,
        'layout-m-0': true,
        'typography-sz-ts': true,
      },
      h4: {
        'typography-f-sf': true,
        'typography-v-r': true,
        'typography-w-500': true,
        'layout-m-0': true,
        'typography-sz-bl': true,
      },
      h5: {
        'typography-f-sf': true,
        'typography-v-r': true,
        'typography-w-500': true,
        'layout-m-0': true,
        'typography-sz-bm': true,
      },
      body: {
        'typography-f-s': true,
        'typography-sz-bm': true,
      },
      caption: {
        'typography-f-s': true,
        'typography-sz-bs': true,
        'color-c-n40': true,
      },
    },
    TextField: {
      container: {
        'typography-sz-bm': true,
        'layout-w-100': true,
        'layout-g-2': true,
        'layout-dsp-flexhor': true,
        'layout-al-c': true,
      },
      label: {
        'layout-flx-0': true,
      },
      element: {
        'typography-sz-bm': true,
        'layout-pt-2': true,
        'layout-pb-2': true,
        'layout-pl-3': true,
        'layout-pr-3': true,
        'border-br-6': true,
        'border-bw-1': true,
        'border-bs-s': true,
        'color-bgc-s': true,
        'color-bc-n70': true,
        'color-c-n10': true,
      },
    },
    Video: {
      'border-br-8': true,
      'layout-el-cv': true,
    },
  },
  elements: {
    a: aLight,
    audio,
    body: bodyLight,
    button: buttonLight,
    h1: h1Light,
    h2: h2Light,
    h3: h3Light,
    h4: {},
    h5: {},
    iframe,
    input: inputLight,
    p: pLight,
    pre: preLight,
    textarea: textareaLight,
    video,
  },
  markdown: {
    p: [...Object.keys(pLight)],
    h1: [...Object.keys(h1Light)],
    h2: [...Object.keys(h2Light)],
    h3: [...Object.keys(h3Light)],
    h4: [],
    h5: [],
    ul: [...Object.keys(unorderedListLight)],
    ol: [...Object.keys(orderedListLight)],
    li: [...Object.keys(listItemLight)],
    a: [...Object.keys(aLight)],
    strong: [],
    em: [],
  },
};
