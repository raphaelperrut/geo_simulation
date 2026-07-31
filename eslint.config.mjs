import eslint from "@eslint/js";
import globals from "globals";
import tseslint from "typescript-eslint";

export default tseslint.config(
  {
    ignores: ["node_modules/**"],
  },
  eslint.configs.recommended,
  ...tseslint.configs.strict,
  ...tseslint.configs.strictTypeChecked.map((config) => ({
    ...config,
    files: ["tools/toolchain/fixtures/**/*.ts"],
  })),
  {
    files: ["tools/toolchain/fixtures/**/*.ts"],
    languageOptions: {
      parserOptions: {
        project: "./tsconfig.base.json",
        tsconfigRootDir: import.meta.dirname,
      },
    },
  },
  {
    files: [
      "{apps,contexts,platform,infra,migrations,tools}/**/*.{js,jsx,ts,tsx,mjs,cjs}",
    ],
    languageOptions: {
      globals: globals.node,
    },
    rules: {
      complexity: ["error", { max: 10, variant: "classic" }],
      "max-lines-per-function": [
        "error",
        {
          max: 49,
          skipBlankLines: false,
          skipComments: false,
          IIFEs: true,
        },
      ],
    },
  },
  {
    files: [
      "{apps,contexts,platform,infra,migrations,tools}/**/*.{ts,tsx}",
    ],
    rules: {
      "no-unused-vars": "off",
      "@typescript-eslint/no-unused-vars": [
        "error",
        {
          args: "all",
          caughtErrors: "all",
          vars: "all",
        },
      ],
    },
  },
);
