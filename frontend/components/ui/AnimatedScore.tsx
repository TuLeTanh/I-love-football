"use client";

import { AnimatePresence, motion } from "motion/react";
import clsx from "clsx";

/**
 * Milestone 4: hiệu ứng update mượt bằng Motion.
 * Mỗi khi `value` đổi (goal mới), số cũ trượt ra + số mới "pop" vào kèm flash màu pitch,
 * thay vì đổi số cụt lủn như trước. Dùng `value` làm key nên chỉ animate khi số THỰC SỰ đổi,
 * không animate mỗi lần refetch trả về số giống cũ.
 */
export default function AnimatedScore({
  value,
  placeholder = "–",
  className,
}: {
  value: number | null;
  placeholder?: string;
  className?: string;
}) {
  return (
    <span className={clsx("relative inline-grid place-items-center overflow-hidden", className)}>
      <AnimatePresence mode="popLayout" initial={false}>
        <motion.span
          key={value ?? "empty"}
          initial={{ y: -14, opacity: 0, scale: 0.6 }}
          animate={{ y: 0, opacity: 1, scale: 1 }}
          exit={{ y: 14, opacity: 0, scale: 0.6 }}
          transition={{ type: "spring", stiffness: 420, damping: 28 }}
          className="col-start-1 row-start-1"
        >
          {value ?? placeholder}
        </motion.span>
      </AnimatePresence>
      {value !== null && (
        <motion.span
          key={`flash-${value}`}
          aria-hidden
          className="pointer-events-none absolute inset-0 -z-10 rounded-md bg-pitch-500/30"
          initial={{ opacity: 0.9, scale: 0.7 }}
          animate={{ opacity: 0, scale: 1.8 }}
          transition={{ duration: 0.6, ease: "easeOut" }}
        />
      )}
    </span>
  );
}
