import {query,mutation } from "./_generated/server";
import {v} from "convex/values";
export const isBlacklisted = query({
  args: {},
  handler: async (ctx) => {
    return await ctx.db.query("blacklisted_channels").collect();
  }
});

export const sentInvite = mutation({
  args: {
    chId: v.string(),
  },
  handler: async (ctx, args) => {

    const id = await ctx.db.insert("requested_channels", { chid:args.chId });
    return id;
  },
});