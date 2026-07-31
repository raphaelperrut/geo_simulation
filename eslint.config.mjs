import eslint from "@eslint/js";
import globals from "globals";
import tseslint from "typescript-eslint";

export default tseslint.config(
  {
    ignores: ["node_modules/**"],
  },
  eslint.configs.recommended,
  ...tseslint.configs.strictTypeChecked,
  {
    files: ["tools/toolchain/fixtures/**/*.ts"],
    languageOptions: {
      globals: globals.node,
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
