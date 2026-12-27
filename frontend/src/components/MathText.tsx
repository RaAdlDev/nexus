import katex from "katex";
import "katex/dist/katex.min.css";


export default function MathText({ text }: { text: string }) {
  return (
    <>
      {text.split(/\\\((.+?)\\\)/s).map((part, index) =>
        index % 2 === 0 ? (
          part
        ) : (
          <span
            key={index}
            dangerouslySetInnerHTML={{ __html: katex.renderToString(part, { throwOnError: false, trust: false }) }}
          />
        ),
      )}
    </>
  );
}
