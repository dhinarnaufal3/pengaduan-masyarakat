import js from "@eslint/js";
import globals from "globals";

export default [
  { ignores: ["**/node_modules/**"] },
  js.configs.recommended,
  { files: ["**/*.js"], languageOptions: { ecmaVersion: 2024, sourceType: "module", globals: globals.node } },
  {
    files: ["frontend/src/services/**/*.js"],
    languageOptions: { sourceType: "script", globals: { ...globals.browser, el: "readonly", api: "readonly" } },
    rules: { "no-redeclare": "off", "no-unused-vars": ["error", { varsIgnorePattern: "^(el|api)$", caughtErrorsIgnorePattern: "^_" }] },
  },
];
